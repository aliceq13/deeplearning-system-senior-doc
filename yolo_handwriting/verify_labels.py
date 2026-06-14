#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""변환된 YOLO 라벨을 이미지에 역오버레이해 변환 정확성을 시각 검증.
사용: python3 verify_labels.py --dataset datasets/finance_smoke --split train --n 4
출력: <dataset>/_verify/*.png (다운스케일)
"""
import os, glob, argparse, random
from PIL import Image, ImageDraw


def draw(dataset, split, n, seed=0):
    imgdir = f"{dataset}/images/{split}"
    labdir = f"{dataset}/labels/{split}"
    outdir = f"{dataset}/_verify"
    os.makedirs(outdir, exist_ok=True)
    imgs = sorted(glob.glob(imgdir + "/*.png"))
    random.Random(seed).shuffle(imgs)
    done = 0
    for img in imgs[: n * 3]:
        stem = os.path.splitext(os.path.basename(img))[0]
        lab = f"{labdir}/{stem}.txt"
        if not os.path.exists(lab):
            continue
        im = Image.open(img).convert("RGB")
        W, H = im.size
        dr = ImageDraw.Draw(im)
        nb = 0
        for line in open(lab):
            p = line.split()
            if len(p) != 5:
                continue
            _, cx, cy, w, h = map(float, p)
            x1 = (cx - w / 2) * W; y1 = (cy - h / 2) * H
            x2 = (cx + w / 2) * W; y2 = (cy + h / 2) * H
            dr.rectangle([x1, y1, x2, y2], outline=(255, 0, 0), width=5)
            nb += 1
        im = im.resize((W // 3, H // 3))
        out = f"{outdir}/{stem}.png"
        im.save(out)
        print(f"saved {out}  boxes={nb}")
        done += 1
        if done >= n:
            break


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--split", default="train")
    ap.add_argument("--n", type=int, default=4)
    a = ap.parse_args()
    draw(a.dataset, a.split, a.n)
