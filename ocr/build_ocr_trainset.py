#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""손글씨 OCR 파인튜닝용 (크롭이미지, 텍스트) 데이터셋 생성.
금융 Training의 GT 박스를 잘라 crop PNG + labels.tsv(상대경로\t텍스트) 작성.
사용: python3 build_ocr_trainset.py --imgs 2000 --out /data1/.../ocr/trocr_data
"""
import os, glob, json, argparse, random
from PIL import Image

BASE = "/data1/vailab02_dir/deeplearning_system/025.OCR 데이터(금융 및 물류)/01-1.정식개방데이터/Training"
IMG = BASE + "/01.원천데이터"
LAB = BASE + "/02.라벨링데이터"


def poly_bbox(b):
    return [min(b["x"]), min(b["y"]), max(b["x"]), max(b["y"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--imgs", type=int, default=2000, help="사용할 원본 이미지 수")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "trocr_data"))
    ap.add_argument("--val-ratio", type=float, default=0.05)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    pairs = []
    for ld in sorted(glob.glob(LAB + "/TL_금융_*")):
        cat = os.path.basename(ld)[len("TL_금융_"):]
        idir = f"{IMG}/TS_금융_{cat}"
        for jf in glob.glob(ld + "/*.json"):
            ident = os.path.splitext(os.path.basename(jf))[0]
            img = f"{idir}/{ident}.png"
            if os.path.exists(img):
                pairs.append((jf, img))
    rng.shuffle(pairs)
    pairs = pairs[: a.imgs]

    cdir = os.path.join(a.out, "crops"); os.makedirs(cdir, exist_ok=True)
    rows = []
    for jf, img in pairs:
        d = json.load(open(jf, encoding="utf-8"))
        im = Image.open(img).convert("RGB")
        ident = d["Images"]["identifier"]
        for b in d["bbox"]:
            txt = str(b.get("data", "")).strip()
            if not txt:
                continue
            x1, y1, x2, y2 = poly_bbox(b)
            if x2 - x1 < 8 or y2 - y1 < 8:
                continue
            name = f"{ident}_{b['id']}.png"
            im.crop((x1, y1, x2, y2)).save(os.path.join(cdir, name))
            rows.append((f"crops/{name}", txt))
    rng.shuffle(rows)
    nval = int(len(rows) * a.val_ratio)
    with open(os.path.join(a.out, "val.tsv"), "w", encoding="utf-8") as f:
        for p, t in rows[:nval]:
            f.write(f"{p}\t{t}\n")
    with open(os.path.join(a.out, "train.tsv"), "w", encoding="utf-8") as f:
        for p, t in rows[nval:]:
            f.write(f"{p}\t{t}\n")
    print(f"crops={len(rows)}  train={len(rows)-nval}  val={nval}  → {a.out}")


if __name__ == "__main__":
    main()
