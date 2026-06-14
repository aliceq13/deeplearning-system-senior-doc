#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""서식별 '필드 슬롯 템플릿' 빌더 — 실모드 '빈 칸 누락' 검출용.
원리: GT는 손글씨(=채워진 값)만 라벨링한다. 같은 서식 다수 샘플에서 GT 박스를
위치로 군집하면 각 '필드 슬롯'이 드러나고, 그 슬롯이 채워진 빈도(freq)가 곧
'필수도'다. freq가 높은 슬롯(거의 항상 채움) = 필수 필드. 새 폼에서 그 슬롯에
손글씨 박스가 없으면 → 누락(missing).
출력: backend/templates.json = {서식: {w,h,n,slots:[{bbox[0..1정규화],dt,freq,required}]}}
사용: python3 build_templates.py [--per 200] [--req 0.85]
"""
import os, json, glob, argparse, statistics

LBASE = ("/data1/vailab02_dir/deeplearning_system/025.OCR 데이터(금융 및 물류)"
         "/01-1.정식개방데이터/Training/02.라벨링데이터")


def rect(b):
    return [min(b["x"]), min(b["y"]), max(b["x"]), max(b["y"])]


def center(r):
    return ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)


def build_type(folder, per, req_freq, dist=0.022):
    jfs = sorted(glob.glob(folder + "/*.json"))[:per]
    if not jfs:
        return None
    clusters = []  # 각: {cx,cy, rects:[], samples:set}
    n = 0
    W = H = None
    for si, jf in enumerate(jfs):
        try:
            d = json.load(open(jf, encoding="utf-8"))
        except Exception:
            continue
        W, H = d["Images"]["width"], d["Images"]["height"]
        n += 1
        for b in d["bbox"]:
            r = rect(b)
            nr = [r[0] / W, r[1] / H, r[2] / W, r[3] / H]      # 정규화
            cx, cy = center(nr)
            dt = int(b.get("data_type", 0))
            # 가장 가까운 클러스터에 할당(없으면 신규)
            best, bd = None, 1e9
            for c in clusters:
                dd = ((c["cx"] - cx) ** 2 + (c["cy"] - cy) ** 2) ** 0.5
                if dd < bd:
                    best, bd = c, dd
            if best is not None and bd < dist:
                best["rects"].append(nr); best["dts"].append(dt); best["samples"].add(si)
                # 러닝 평균으로 중심 갱신
                k = len(best["rects"])
                best["cx"] += (cx - best["cx"]) / k
                best["cy"] += (cy - best["cy"]) / k
            else:
                clusters.append({"cx": cx, "cy": cy, "rects": [nr], "dts": [dt], "samples": {si}})
    slots = []
    for c in clusters:
        freq = len(c["samples"]) / max(n, 1)
        if freq < 0.15:            # 너무 드문 군집(노이즈) 제외
            continue
        xs1 = statistics.median(r[0] for r in c["rects"])
        ys1 = statistics.median(r[1] for r in c["rects"])
        xs2 = statistics.median(r[2] for r in c["rects"])
        ys2 = statistics.median(r[3] for r in c["rects"])
        dt = statistics.mode(c["dts"]) if c["dts"] else 0
        slots.append({"bbox": [round(xs1, 4), round(ys1, 4), round(xs2, 4), round(ys2, 4)],
                      "dt": dt, "freq": round(freq, 3), "required": freq >= req_freq})
    slots.sort(key=lambda s: (s["bbox"][1], s["bbox"][0]))
    return {"w": W, "h": H, "n": n, "slots": slots}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=200, help="서식당 샘플 수")
    ap.add_argument("--req", type=float, default=0.85, help="필수 슬롯 freq 임계")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "templates.json"))
    a = ap.parse_args()
    out = {}
    for folder in sorted(glob.glob(LBASE + "/TL_*")):
        if not os.path.isdir(folder):
            continue
        name = os.path.basename(folder)
        t = build_type(folder, a.per, a.req)
        if t:
            req = sum(s["required"] for s in t["slots"])
            out[name] = t
            print(f"{name}: {t['n']}샘플 → 슬롯 {len(t['slots'])}개(필수 {req})")
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"\n저장: {a.out}  ({len(out)} 서식)")


if __name__ == "__main__":
    main()
