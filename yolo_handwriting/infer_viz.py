#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""학습된 YOLO26 손글씨 탐지기를 Val 이미지에 추론·시각화.
사용: python3 infer_viz.py --weights runs/detect/.../best.pt --data datasets/finance_smoke/data.yaml --n 8 --device 4
출력: <weights_dir>/viz_pred/*.jpg
"""
import argparse, os, glob, random, yaml
from ultralytics import YOLO


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--imgsz", type=int, default=1280)
    ap.add_argument("--conf", type=float, default=0.25)
    ap.add_argument("--device", default="0")
    a = ap.parse_args()

    cfg = yaml.safe_load(open(a.data))
    valdir = os.path.join(cfg["path"], cfg["val"])
    imgs = glob.glob(valdir + "/*.png")
    random.Random(0).shuffle(imgs)
    imgs = imgs[: a.n]

    outdir = os.path.join(os.path.dirname(os.path.abspath(a.weights)), "viz_pred")
    os.makedirs(outdir, exist_ok=True)
    model = YOLO(a.weights)
    res = model.predict(imgs, imgsz=a.imgsz, conf=a.conf, device=a.device, verbose=False)
    for r in res:
        name = os.path.splitext(os.path.basename(r.path))[0] + "_pred.jpg"
        r.save(filename=os.path.join(outdir, name))
        print(f"{name}: {len(r.boxes)} boxes")
    print("saved ->", outdir)


if __name__ == "__main__":
    main()
