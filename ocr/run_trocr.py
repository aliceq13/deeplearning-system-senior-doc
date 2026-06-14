#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한국어 TrOCR 크롭 OCR → eval_cer 입력 JSON. 기본 ddobokki/ko-trocr(zero-shot).
파인튜닝 가중치 경로를 --model로 주면 파인튜닝 모델 평가.
실행(dsocr env): CUDA_VISIBLE_DEVICES=5 HF_HOME=.../.hfcache \
  /home/vailab02/anaconda3/envs/dsocr/bin/python -u run_trocr.py --model ddobokki/ko-trocr --n 15 --out ocr_trocr.json
"""
import os, sys, json, argparse
import torch
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_deepseek import load_pairs, gt_boxes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="ddobokki/ko-trocr")
    ap.add_argument("--n", type=int, default=15)
    ap.add_argument("--out", default="ocr_trocr.json")
    a = ap.parse_args()
    from transformers import VisionEncoderDecoderModel, TrOCRProcessor
    try:
        proc = TrOCRProcessor.from_pretrained(a.model)
    except Exception:
        from transformers import AutoProcessor
        proc = AutoProcessor.from_pretrained(a.model)
    model = VisionEncoderDecoderModel.from_pretrained(a.model).to("cuda").eval()
    items = []
    for jf, img in load_pairs(a.n):
        gt = gt_boxes(jf)
        im = Image.open(img).convert("RGB")
        pred = []
        for g in gt:
            crop = im.crop(g["bbox"])
            pv = proc(images=crop, return_tensors="pt").pixel_values.to("cuda")
            with torch.no_grad():
                ids = model.generate(pv, max_new_tokens=32)
            txt = proc.batch_decode(ids, skip_special_tokens=True)[0].strip()
            pred.append({"bbox": g["bbox"], "text": txt})
        items.append({"gt": gt, "pred": pred})
        print(f"{os.path.basename(img)}: {len(gt)} boxes", flush=True)
    json.dump({"items": items}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print("saved", a.out)


if __name__ == "__main__":
    main()
