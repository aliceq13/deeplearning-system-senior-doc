#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T6 베이스라인: EasyOCR(한국어+영어)로 손글씨 박스 크롭 OCR → eval_cer 입력 JSON.
DeepSeek-OCR이 한글 손글씨에 부적합해 작동하는 베이스라인 확보용.
실행(dsocr env): CUDA_VISIBLE_DEVICES=5 \
  /home/vailab02/anaconda3/envs/dsocr/bin/python -u run_easyocr.py --n 15 --out ocr_easyocr.json
"""
import os, sys, json, argparse
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_deepseek import load_pairs, gt_boxes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=15)
    ap.add_argument("--out", default="ocr_easyocr.json")
    a = ap.parse_args()
    import easyocr
    reader = easyocr.Reader(["ko", "en"], gpu=True)
    items = []
    for jf, img in load_pairs(a.n):
        gt = gt_boxes(jf)
        im = Image.open(img).convert("RGB")
        pred = []
        for g in gt:
            crop = np.array(im.crop(g["bbox"]))
            try:
                res = reader.readtext(crop, detail=0, paragraph=True)
                txt = " ".join(res).strip()
            except Exception:
                txt = ""
            pred.append({"bbox": g["bbox"], "text": txt})
        items.append({"gt": gt, "pred": pred})
        print(f"{os.path.basename(img)}: {len(gt)} boxes", flush=True)
    json.dump({"items": items}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print("saved", a.out, len(items), "images")


if __name__ == "__main__":
    main()
