#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stage3 오류주입 평가셋 빌더 (논문 핵심 Ablation용).
정상 금융 서식(실데이터)에서 필드를 뽑아, 3종 오류를 통제 주입한 평가셋(JSONL)을 만든다.
오류 유형:
  - missing_required : 필수 기입칸을 빈칸으로(text=""). 위치(빈 박스)로만 감지 가능 → 위치정보 가치 검증.
  - format_error     : 숫자/혼합 필드 형식 훼손(주민번호/전화/계좌 자릿수·구분자).
  - region_conflict  : 모순 행정구역 쌍 주입(예 '부산광역시'+'서산시'(충남)).
각 샘플은 (a)텍스트만 (b)텍스트+위치 두 입력 뷰로 동일하게 평가된다(ablation).
GPU 불필요. 사용:
  python3 inject_errors.py --n 400 --out eval_set.jsonl
"""
import os, json, glob, argparse, random, copy
import region as RG  # 검증된 한국 행정구역 DB(228 시군구)

VAL_LABEL = ("/data1/vailab02_dir/deeplearning_system/025.OCR 데이터(금융 및 물류)"
             "/01-1.정식개방데이터/Validation/02.라벨링데이터")

# 통제된 '불가능한' 행정구역 쌍 (province, wrong_district) — wrong_district는 타 시도 소속
CONFLICTS = [("부산광역시", "서산시"), ("서울특별시", "해운대구"),
             ("대구광역시", "강남구"), ("광주광역시", "수성구"), ("인천광역시", "유성구")]
ADDR_SUFFIX = ("시", "군", "구", "도", "동", "리", "로", "길")


def poly_bbox(b):
    return [min(b["x"]), min(b["y"]), max(b["x"]), max(b["y"])]


def load_fields(jf):
    d = json.load(open(jf, encoding="utf-8"))
    W, H = d["Images"]["width"], d["Images"]["height"]
    fields = []
    for b in d["bbox"]:
        fields.append({"id": int(b["id"]), "text": str(b.get("data", "")),
                       "bbox": poly_bbox(b), "data_type": int(b.get("data_type", 0))})
    return d["Images"]["identifier"], W, H, fields


def corrupt_format(text, rng):
    # 숫자전용 필드에 비숫자 문자 주입 → 형식 위반(규칙으로 명확히 감지 가능)
    idxs = [i for i, c in enumerate(text) if c.isdigit()]
    if not idxs:
        return text + "X"
    i = rng.choice(idxs)
    return text[:i] + "X" + text[i + 1:]


def normalize_addresses(fields):
    """주소류 필드를 '서울특별시/강남구/역삼동/테헤란로'로 정규화(우연한 불일치 제거).
    → clean·missing·format 변형이 진짜로 일관됨(LLM 과탐 방지)."""
    # 정규화 값은 CONFLICTS의 wrong_district와 겹치면 안 됨(중복 flag 방지) → '송파구' 사용
    mp = [("도", "서울특별시"), ("시", "서울특별시"), ("군", "송파구"), ("구", "송파구"),
          ("동", "잠실동"), ("리", "잠실동"), ("로", "올림픽로"), ("길", "올림픽로")]
    for f in fields:
        if f["data_type"] == 0 and f["text"]:
            for suf, val in mp:
                if f["text"].endswith(suf):
                    f["text"] = val
                    break
    return fields


def make_variants(form_id, fields, rng):
    """clean + 3개 오류 변형 샘플 리스트 반환."""
    fields = normalize_addresses([dict(f) for f in fields])  # 일관 주소 베이스
    out = []
    base = {"form_id": form_id, "fields": fields, "gt_issues": []}
    out.append({**copy.deepcopy(base), "variant": "clean"})

    # missing_required: 한국어 필드 하나 빈칸
    kor = [f for f in fields if f["data_type"] == 0 and f["text"]]
    if kor:
        fl = copy.deepcopy(fields); tgt = rng.choice([f["id"] for f in kor])
        for f in fl:
            if f["id"] == tgt:
                f["text"] = ""
        out.append({"form_id": form_id, "variant": "missing", "fields": fl,
                    "gt_issues": [{"field_id": tgt, "type": "missing_required"}]})

    # format_error: 숫자전용(data_type=2) 필드에 비숫자 주입
    num = [f for f in fields if f["data_type"] == 2 and any(c.isdigit() for c in f["text"])]
    if num:
        fl = copy.deepcopy(fields); tgt = rng.choice([f["id"] for f in num])
        for f in fl:
            if f["id"] == tgt:
                f["text"] = corrupt_format(f["text"], rng)
        out.append({"form_id": form_id, "variant": "format", "fields": fl,
                    "gt_issues": [{"field_id": tgt, "type": "format_error"}]})

    # region_conflict: 주소를 한 시도로 일관 정규화 후, 한 시군구만 '타 시도 소속'으로 훼손.
    # 검증된 행정구역 DB(228 시군구)에서 (시도, 실소속 시군구, 타시도 시군구)를 뽑아 GT를 명확히 함.
    prov_fields = [f for f in fields if f["text"] == "서울특별시"]   # normalize 후 시/도 필드
    dist_fields = [f for f in fields if f["text"] == "송파구"]       # normalize 후 시군구 필드
    if prov_fields and dist_fields:
        prov, wrong = RG.random_conflict(rng)          # 예: ('부산광역시','서산시'(충남))
        real_d = RG.real_district(prov, rng)           # 예: '해운대구' (prov 실소속)
        if wrong and real_d:
            fl = copy.deepcopy(fields)
            for f in fl:
                if f["text"] == "서울특별시":
                    f["text"] = prov
                elif f["text"] == "송파구":
                    f["text"] = real_d
            tgt = rng.choice([f["id"] for f in fl if f["text"] == real_d])
            for f in fl:
                if f["id"] == tgt:
                    f["text"] = wrong                  # 이 칸만 모순(나머지 주소는 prov와 일관)
            out.append({"form_id": form_id, "variant": "region", "fields": fl,
                        "gt_issues": [{"field_id": tgt, "type": "region_conflict"}]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=400, help="원본 폼 수(각 폼당 최대 4변형)")
    ap.add_argument("--out", default="eval_set.jsonl")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    jfs = []
    for d in sorted(glob.glob(VAL_LABEL + "/VL_금융_*")):
        if os.path.isdir(d):
            jfs += glob.glob(d + "/*.json")
    rng.shuffle(jfs)
    jfs = jfs[: a.n]

    n_samp = 0
    cnt = {"clean": 0, "missing": 0, "format": 0, "region": 0}
    with open(a.out, "w", encoding="utf-8") as w:
        for jf in jfs:
            try:
                fid, W, H, fields = load_fields(jf)
            except Exception:
                continue
            if len(fields) < 3:
                continue
            for s in make_variants(fid, fields, rng):
                s["img_w"], s["img_h"] = W, H
                w.write(json.dumps(s, ensure_ascii=False) + "\n")
                cnt[s["variant"]] += 1
                n_samp += 1
    print(f"평가셋 생성: {a.out}  총 {n_samp}샘플  분포={cnt}")


if __name__ == "__main__":
    main()
