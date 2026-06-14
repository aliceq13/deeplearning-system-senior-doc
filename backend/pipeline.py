#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""파이프라인 오케스트레이터 (stage1 YOLO → stage2 OCR → stage3 판단자).
- demo 모드: 실 GT 데이터 + 규칙 판단자 → GPU 없이 ReviewResult 생성(프론트 연동·시연용).
- real 모드: YOLO best.pt + DeepSeek-OCR + Qwen3-8B (GPU 학습 종료 후 활성).
계약(ReviewResult)은 DESIGN.md §3 / frontend lib/types.ts 와 동일.
"""
import os, sys, json, glob, copy, random

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "judge"))
from judge_rule import build_view, rule_judge  # noqa: E402  (stage3 재사용)

BASE = "/data1/vailab02_dir/deeplearning_system/025.OCR 데이터(금융 및 물류)/01-1.정식개방데이터"
# 프론트 public/sample-form.png 의 원본(오버레이 정렬 위해 동일 식별자 사용)
DEMO_ID = "IMG_OCR_6_F_0018602"
DEMO_JSON = f"{BASE}/Training/02.라벨링데이터/TL_금융_1.은행_1-1.신고서/{DEMO_ID}.json"

SEV = {"missing_required": "error", "region_conflict": "error", "format_error": "warning",
       "context_warning": "warning"}
MSG = {
    "missing_required": ("필요한 칸이 비어 있어요.", "이 칸에 내용을 적어 주세요."),
    "region_conflict": ("주소가 서로 맞지 않아요.", "시와 군/구가 맞는지 확인해 주세요."),
    "format_error": ("숫자 칸의 형식이 평소와 달라요.", "숫자만 바르게 적었는지 확인해 주세요."),
    "context_warning": ("확인이 필요한 내용이 있어요.", "내용을 다시 확인해 주세요."),
}


def _poly_bbox(b):
    return [min(b["x"]), min(b["y"]), max(b["x"]), max(b["y"])]


def _data_url(path):
    """업로드 이미지를 data URL로 인라인 → 프론트가 업로드한 그 이미지 위에 박스 오버레이."""
    import base64, mimetypes
    mt = mimetypes.guess_type(path)[0] or "image/png"
    with open(path, "rb") as f:
        return f"data:{mt};base64," + base64.b64encode(f.read()).decode()


def _load_fields(jf):
    d = json.load(open(jf, encoding="utf-8"))
    W, H = d["Images"]["width"], d["Images"]["height"]
    fields = [{"id": int(b["id"]), "text": str(b.get("data", "")),
               "bbox": _poly_bbox(b), "data_type": int(b.get("data_type", 0))} for b in d["bbox"]]
    return d["Images"]["identifier"], W, H, fields


def _to_review(image_id, image_url, W, H, fields, issues):
    issue_objs = []
    by = {f["id"]: f for f in fields}
    for it in issues:
        fid = it.get("field_id"); t = it["type"]
        dm, df = MSG.get(t, ("확인이 필요해요.", "내용을 확인해 주세요."))
        msg = it.get("message") or dm          # LLM 등 이슈가 자체 메시지를 주면 그걸 사용
        fix = it.get("fix") or df
        sev = it.get("severity") or SEV.get(t, "warning")
        bbox = by[fid]["bbox"] if fid in by else it.get("bbox", [0, 0, 0, 0])
        issue_objs.append({"field_id": fid if fid is not None else -1, "type": t, "severity": sev,
                           "message": msg, "fix": fix, "bbox": bbox})
    errs = sum(i["severity"] == "error" for i in issue_objs)
    warns = sum(i["severity"] == "warning" for i in issue_objs)
    return {
        "image_id": image_id, "image_url": image_url, "width": W, "height": H,
        "fields": [{"id": f["id"], "bbox": f["bbox"], "text": f["text"],
                    "data_type": f["data_type"], "ocr_conf": 0.9} for f in fields],
        "issues": issue_objs,
        "summary": {"checked": len(fields), "errors": errs, "warnings": warns},
    }


def demo_review(inject=True, seed=0):
    """GPU 없이: 데모 폼 + (선택)오류 주입 + 규칙 판단자(with_position) → ReviewResult."""
    rng = random.Random(seed)
    image_id, W, H, fields = _load_fields(DEMO_JSON)
    if inject:
        # 시연용으로 1개 빈칸(missing) + 1개 모순주소(region) 주입
        kor = [f for f in fields if f["data_type"] == 0 and f["text"]]
        if len(kor) >= 3:
            kor[0]["text"] = ""                         # missing
            kor[1]["text"] = "부산광역시"               # region pair
            kor[2]["text"] = "서산시"
    issues = rule_judge(build_view({"fields": fields}, "with_position"), "with_position")
    return _to_review(image_id, "/sample-form.png", W, H, fields, issues)


_YOLO = None
_OCR = None
BEST_PT = "/data1/vailab02_dir/deeplearning_system/yolo_handwriting/runs/detect/full/weights/best.pt"
OCR_MODEL = os.environ.get("OCR_MODEL", os.path.join(_HERE, "..", "ocr", "runs_trocr", "best"))
sys.path.insert(0, os.path.join(_HERE, "..", "ocr"))


def _ocr_boxes(image_path, boxes, device="cuda:0", batch=24):
    """파인튜닝 ko-TrOCR로 박스 크롭들을 배치 OCR → 텍스트 리스트(라이브 데모용 가속)."""
    global _OCR
    import torch
    from PIL import Image
    from transformers import TrOCRProcessor, VisionEncoderDecoderModel
    from transformers.utils import logging as _hl
    _hl.set_verbosity_error()                       # max_length 경고 등 소음 제거
    if _OCR is None:
        proc = TrOCRProcessor.from_pretrained(OCR_MODEL)
        m = VisionEncoderDecoderModel.from_pretrained(OCR_MODEL).to(device).eval()
        _OCR = (proc, m, device)
    proc, m, dev = _OCR
    im = Image.open(image_path).convert("RGB")
    crops = [im.crop([int(x) for x in b]) for b in boxes]
    out = []
    for i in range(0, len(crops), batch):           # 배치 단위로 한 번에 generate
        pv = proc(images=crops[i:i + batch], return_tensors="pt").pixel_values.to(dev)
        with torch.no_grad():
            ids = m.generate(pv, max_new_tokens=32)
        out.extend(t.strip() for t in proc.batch_decode(ids, skip_special_tokens=True))
    return out


def _infer_dtype(t):
    s = t.replace(" ", "")
    if s and all(c in "0123456789-.,/" for c in s):
        return 2
    return 0


def _iou(a, b):
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    inter = iw * ih
    if inter == 0:
        return 0.0
    return inter / ((a[2]-a[0])*(a[3]-a[1]) + (b[2]-b[0])*(b[3]-b[1]) - inter)


def _gt_json_for(image_path):
    """데이터셋 이미지면 대응 라벨 json 경로(없으면 None). OCR placeholder(=GT)용."""
    ident = os.path.splitext(os.path.basename(image_path))[0]
    for ld in glob.glob(f"{BASE}/*/02.라벨링데이터/*/{ident}.json"):
        return ld
    return None


_TEMPLATES = None
TEMPLATES_JSON = os.path.join(_HERE, "templates.json")


def _load_templates():
    global _TEMPLATES
    if _TEMPLATES is None:
        try:
            _TEMPLATES = json.load(open(TEMPLATES_JSON, encoding="utf-8"))
        except Exception:
            _TEMPLATES = {}
    return _TEMPLATES


def _center_in(slot, cx, cy, m=0.0):
    return (slot[0] - m) <= cx <= (slot[2] + m) and (slot[1] - m) <= cy <= (slot[3] + m)


def template_missing(pred_boxes, W, H, min_ratio=0.6, min_req=5, max_missing=10):
    """탐지된 손글씨로 서식 템플릿을 식별 → 채워지지 않은 '필수 슬롯'을 누락으로 반환.
    원리: GT는 손글씨만 라벨 → 거의 항상 채워지는 슬롯=필수. 새 폼에서 그 슬롯에
    박스가 없으면 빈 칸. return [{bbox(픽셀), dt}]. (build_templates.py로 생성한 templates.json 사용)"""
    tmpls = _load_templates()
    if not tmpls or not pred_boxes:
        return []
    centers = [((b[0] + b[2]) / 2 / W, (b[1] + b[3]) / 2 / H) for b in pred_boxes]
    best, best_matched, best_req = None, -1, None
    for name, t in tmpls.items():
        # anchors = 폼 '식별'용(채워진 필드). 없으면 legacy: required 슬롯을 식별에도 사용.
        anchors = t.get("anchors") or [s for s in t["slots"] if s.get("required")]
        if len(anchors) < min_req:
            continue
        matched = sum(any(_center_in(a["bbox"], cx, cy, 0.005) for cx, cy in centers) for a in anchors)
        if matched / len(anchors) >= min_ratio and matched > best_matched:
            best, best_matched = name, matched
            best_req = [s for s in t["slots"] if s.get("required")]   # 비면 누락으로 플래그할 슬롯
    if best is None:
        return []
    miss = []
    for s in best_req:
        if not any(_center_in(s["bbox"], cx, cy, 0.005) for cx, cy in centers):
            x1, y1, x2, y2 = s["bbox"]
            miss.append({"bbox": [int(x1 * W), int(y1 * H), int(x2 * W), int(y2 * H)], "dt": s["dt"]})
    return miss if len(miss) <= max_missing else []   # 너무 많으면 서식 오식별 가능 → 보류


def attach_labels(fields, W, H):
    """매칭된 템플릿의 라벨된 anchor를 탐지 필드에 붙인다(LLM 형식·논리 판단의 칸 이름)."""
    tmpls = _load_templates()
    if not tmpls:
        return
    cents = [((f["bbox"][0]+f["bbox"][2])/2/W, (f["bbox"][1]+f["bbox"][3])/2/H) for f in fields if f.get("bbox")]
    best_m, best_anc = -1, None
    for name, t in tmpls.items():
        anc = t.get("anchors") or []
        if not anc or not any(a.get("label") for a in anc):
            continue
        m = sum(any(_center_in(a["bbox"], cx, cy, 0.005) for cx, cy in cents) for a in anc)
        if m / len(anc) >= 0.6 and m > best_m:
            best_m, best_anc = m, anc
    if not best_anc:
        return
    for f in fields:
        b = f.get("bbox")
        if not b:
            continue
        cx, cy = (b[0]+b[2])/2/W, (b[1]+b[3])/2/H
        for a in best_anc:
            if a.get("label") and _center_in(a["bbox"], cx, cy, 0.01):
                f["label"] = a["label"]
                break


def real_review(image_path, device="0"):
    """real 모드: ① YOLO(best.pt) 실탐지 → ② OCR(데이터셋이면 GT텍스트 placeholder, 그 외 subprocess TODO)
    → ③ Qwen3.5-9B 판단자 → ReviewResult. (YOLO·Qwen은 main env 동거 가능; DeepSeek는 별 env라 subprocess.)"""
    global _YOLO
    from ultralytics import YOLO
    if _YOLO is None:
        _YOLO = YOLO(BEST_PT)
    # device를 ultralytics에 정수로 넘기면 CUDA_VISIBLE_DEVICES를 덮어써 Qwen이 엉뚱한 GPU로 감.
    # → 외부 CUDA_VISIBLE_DEVICES를 그대로 따르도록 device 미지정(auto=가시 cuda:0).
    r = _YOLO.predict(image_path, imgsz=1280, conf=0.25, verbose=False)[0]
    H, W = r.orig_shape
    pred = [[float(v) for v in b] for b in r.boxes.xyxy.cpu().numpy()]

    # ② OCR: 파인튜닝 ko-TrOCR 실인식(실패 시 GT/빈값 폴백)
    texts = None
    if os.environ.get("OCR_MODE", "real") == "real" and os.path.isdir(OCR_MODEL):
        try:
            texts = _ocr_boxes(image_path, pred)
        except Exception as e:
            print("[real_review] OCR 실패 → 폴백:", type(e).__name__, e)
    gt = []
    jf = _gt_json_for(image_path)
    if jf:
        d = json.load(open(jf, encoding="utf-8"))
        gt = [{"bbox": _poly_bbox(b), "text": str(b.get("data", "")),
               "dt": int(b.get("data_type", 0))} for b in d["bbox"]]
    fields = []
    for i, pb in enumerate(pred):
        if texts is not None:                       # 실제 OCR 결과
            txt, dt = texts[i], _infer_dtype(texts[i])
        else:                                        # GT 폴백(데이터셋 이미지)
            best, bi = 0.0, -1
            for j, g in enumerate(gt):
                v = _iou(pb, g["bbox"])
                if v > best:
                    best, bi = v, j
            txt = gt[bi]["text"] if bi >= 0 and best >= 0.3 else ""
            dt = gt[bi]["dt"] if bi >= 0 and best >= 0.3 else 0
        fields.append({"id": i + 1, "text": txt, "bbox": [int(x) for x in pb], "data_type": dt})

    # ③ 판단자 (역할 분해, 실폼): 형식=규칙 · 주소=행정구역 KB(행 단위) · 누락(맥락)=경량 LLM(선택).
    #    빈 칸(구조적 누락)은 ④ 템플릿이 담당. Qwen 없이도 규칙+KB+템플릿으로 동작(데모 가속/안정).
    sys.path.insert(0, os.path.join(_HERE, "..", "judge"))
    from judge_rule import build_view, rule_judge
    import region as RG
    view = build_view({"fields": fields}, "with_position")
    issues = [i for i in rule_judge(view, "with_position") if i["type"] == "format_error"]
    # 주소 모순: 행(row) 단위로 묶어 시도↔시군구 + 광역시 자치구 검증 → 다중주소 폼도 오탐 차단.
    issues += RG.region_conflict_grouped(fields)
    # 누락 '맥락' 판단은 LLM 몫이지만 선택(JUDGE_HYBRID=1). 미설정 시 구조적 빈칸(④)만으로 충분.
    if os.environ.get("JUDGE_HYBRID"):
        try:
            from judge_qwen_hf import qwen_judge
            issues += [i for i in qwen_judge(view, "with_position") if i["type"] == "missing_required"]
        except Exception as e:
            print("[real_review] qwen(missing) 건너뜀:", type(e).__name__, e)
    # LLM 비정형·맥락(역할 분해의 'LLM 몫'): 규칙으로 못 정하는 교차/의미 모순·상식 위반 (예: 이름 불일치).
    if os.environ.get("JUDGE_LLM") or os.environ.get("JUDGE_HYBRID"):
        attach_labels(fields, W, H)          # 템플릿의 칸 이름을 붙여 LLM 판단 신뢰도↑
        try:
            from judge_context import context_review
            issues += context_review(fields)
        except Exception as e:
            print("[real_review] context(LLM) 건너뜀:", type(e).__name__, e)

    # ④ 빈 칸 누락(템플릿 기반): YOLO는 손글씨만 탐지하므로 빈 칸은 박스가 없음 →
    #    서식 템플릿의 '필수 슬롯' 중 탐지 박스가 없는 곳을 누락으로 추가.
    if os.environ.get("TEMPLATE_MISSING", "1") != "0":
        for m in template_missing(pred, W, H):
            nid = max((f["id"] for f in fields), default=0) + 1
            fields.append({"id": nid, "text": "", "bbox": m["bbox"], "data_type": m["dt"]})
            issues.append({"field_id": nid, "type": "missing_required"})

    image_id = os.path.splitext(os.path.basename(image_path))[0]
    return _to_review(image_id, _data_url(image_path), W, H, fields, issues)
