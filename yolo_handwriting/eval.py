#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YOLO26 손글씨 탐지 평가. 전체 + form_type(카테고리)별 mAP 분해.
사용: python3 eval.py --weights runs/detect/.../best.pt --data datasets/finance/data.yaml --device 4
"""
import argparse, os, glob, yaml, collections, tempfile
from ultralytics import YOLO


def run_val(model, data_yaml, imgsz, device, split_name):
    m = model.val(data=data_yaml, imgsz=imgsz, device=device, verbose=False, plots=False)
    b = m.box
    print(f"[{split_name:28s}] mAP50={b.map50:.4f}  mAP50-95={b.map:.4f}  P={b.mp:.4f}  R={b.mr:.4f}")
    return dict(map50=float(b.map50), map=float(b.map), p=float(b.mp), r=float(b.mr))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--imgsz", type=int, default=1280)
    ap.add_argument("--device", default="0")
    ap.add_argument("--per-form", action="store_true", help="form_type별 분해 평가")
    a = ap.parse_args()

    model = YOLO(a.weights)
    print("=== 전체 Val ===")
    run_val(model, a.data, a.imgsz, a.device, "ALL")

    if a.per_form:
        cfg = yaml.safe_load(open(a.data))
        base = cfg["path"]
        valdir = os.path.join(base, cfg["val"])
        imgs = glob.glob(valdir + "/*.png")
        groups = collections.defaultdict(list)
        for p in imgs:
            cat = os.path.basename(p).split("__")[0]   # 예: 1.은행_1-1.신고서
            groups[cat].append(p)
        print(f"\n=== form_type별 ({len(groups)}개 카테고리) ===")
        tmpd = tempfile.mkdtemp(prefix="evalcat_")
        for cat, plist in sorted(groups.items()):
            listf = os.path.join(tmpd, cat.replace("/", "_") + ".txt")
            open(listf, "w").write("\n".join(plist) + "\n")
            ty = os.path.join(tmpd, cat.replace("/", "_") + ".yaml")
            with open(ty, "w") as f:
                f.write(f"path: {base}\ntrain: {listf}\nval: {listf}\nnc: 1\nnames: ['handwriting']\n")
            run_val(model, ty, a.imgsz, a.device, f"{cat} (n={len(plist)})")


if __name__ == "__main__":
    main()
