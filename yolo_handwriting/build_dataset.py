#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI-Hub 025.OCR(금융) → YOLO 손글씨 탐지 데이터셋 빌더.
- 금융(은행/보험/증권)만, 단일 클래스 'handwriting'(id 0).
- bbox 4점 polygon → 축정렬 bbox(min/max) → 정규화 (cx,cy,w,h).
- 이미지는 심링크(180GB 복사 회피). AI-Hub Training→train, Validation→val.
사용:
  python3 build_dataset.py --mode smoke --smoke-n 2500
  python3 build_dataset.py --mode full
"""
import os, json, glob, argparse, random
from PIL import Image

ROOT = "/data1/vailab02_dir/deeplearning_system/025.OCR 데이터(금융 및 물류)"
BASE = ROOT + "/01-1.정식개방데이터"
OUT  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datasets")

# split -> (AI-Hub 폴더, 라벨 접두, 이미지 접두)
SPLITS = {
    "train": ("Training",   "TL_금융_", "TS_금융_"),
    "val":   ("Validation", "VL_금융_", "VS_금융_"),
}


def label_dirs(split):
    subdir, lpref, _ = SPLITS[split]
    p = f"{BASE}/{subdir}/02.라벨링데이터"
    return sorted(d for d in glob.glob(f"{p}/{lpref}*") if os.path.isdir(d))


def img_dir_and_cat(split, ldir):
    subdir, lpref, spref = SPLITS[split]
    cat = os.path.basename(ldir)[len(lpref):]          # 예: 1.은행_1-1.신고서
    return f"{BASE}/{subdir}/01.원천데이터/{spref}{cat}", cat


def poly_to_yolo(b, W, H):
    xs, ys = b.get("x"), b.get("y")
    if not xs or not ys:
        return None
    xmin = max(0.0, min(xs)); xmax = min(float(W), max(xs))
    ymin = max(0.0, min(ys)); ymax = min(float(H), max(ys))
    bw, bh = xmax - xmin, ymax - ymin
    if bw <= 1 or bh <= 1:
        return None
    return f"0 {(xmin+xmax)/2/W:.6f} {(ymin+ymax)/2/H:.6f} {bw/W:.6f} {bh/H:.6f}"


def gather(split):
    items = []  # (json, img, stem, cat)
    for ld in label_dirs(split):
        idir, cat = img_dir_and_cat(split, ld)
        catkey = cat.replace("/", "_").replace(" ", "")
        for jf in glob.glob(ld + "/*.json"):
            ident = os.path.splitext(os.path.basename(jf))[0]
            items.append((jf, f"{idir}/{ident}.png", f"{catkey}__{ident}", cat))
    return items


def build(mode, smoke_n, seed=0):
    name = "finance_smoke" if mode == "smoke" else "finance"
    rng = random.Random(seed)
    print(f"=== build dataset: {name} ===")
    for split in ("train", "val"):
        items = gather(split)
        if mode == "smoke":
            by = {}
            for it in items:
                by.setdefault(it[3], []).append(it)
            target = smoke_n if split == "train" else max(1, smoke_n // 5)
            per = max(1, target // max(1, len(by)))
            picked = []
            for lst in by.values():
                picked += rng.sample(lst, min(per, len(lst)))
            items = picked
        imgout = f"{OUT}/{name}/images/{split}"
        labout = f"{OUT}/{name}/labels/{split}"
        os.makedirs(imgout, exist_ok=True)
        os.makedirs(labout, exist_ok=True)
        n_ok = n_box = n_skip = 0
        for jf, img, stem, cat in items:
            if not os.path.exists(img):
                n_skip += 1; continue
            try:
                d = json.load(open(jf, encoding="utf-8"))
                W, H = Image.open(img).size          # 실제 이미지 크기(헤더만 읽음)
            except Exception:
                n_skip += 1; continue
            lines = [ln for b in d.get("bbox", []) if (ln := poly_to_yolo(b, W, H))]
            if not lines:
                n_skip += 1; continue
            dst = f"{imgout}/{stem}.png"
            if not os.path.lexists(dst):
                os.symlink(img, dst)
            with open(f"{labout}/{stem}.txt", "w") as f:
                f.write("\n".join(lines) + "\n")
            n_ok += 1; n_box += len(lines)
        print(f"[{name}/{split}] images={n_ok}  boxes={n_box}  skipped={n_skip}  "
              f"(avg {n_box/max(1,n_ok):.1f} box/img)")
    yml = f"{OUT}/{name}/data.yaml"
    with open(yml, "w") as f:
        f.write(f"path: {OUT}/{name}\ntrain: images/train\nval: images/val\n"
                f"nc: 1\nnames: ['handwriting']\n")
    print("data.yaml ->", yml)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["smoke", "full"], default="smoke")
    ap.add_argument("--smoke-n", type=int, default=2500)
    a = ap.parse_args()
    build(a.mode, a.smoke_n)
