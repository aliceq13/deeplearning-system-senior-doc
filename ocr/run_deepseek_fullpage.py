#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T7: DeepSeek-OCR 전체 페이지 OCR(grounding) 탐색.
페이지 전체를 한 번에 OCR해 (한글 손글씨가 단어크롭보다 잘 되는지) raw 출력 확인.
실행(dsocr env): CUDA_VISIBLE_DEVICES=5 HF_HOME=.../.hfcache \
  /home/vailab02/anaconda3/envs/dsocr/bin/python -u run_deepseek_fullpage.py --n 3 --device 0
"""
import os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_deepseek import load_model, load_pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--device", default="0")
    a = ap.parse_args()
    tok, model = load_model(a.device)
    tmp = "/tmp/ds_full"; os.makedirs(tmp, exist_ok=True)
    for jf, img in load_pairs(a.n):
        for tag, prompt in [("grounding", "<image>\n<|grounding|>Convert the document to text."),
                            ("freeocr", "<image>\nFree OCR.")]:
            try:
                out = model.infer(tok, prompt=prompt, image_file=img, output_path=tmp,
                                  base_size=1024, image_size=1024, crop_mode=True,
                                  save_results=False, eval_mode=True)
            except Exception as e:
                out = f"<ERR {type(e).__name__}: {e}>"
            print(f"\n===== {os.path.basename(img)} [{tag}] =====", flush=True)
            print(repr(str(out)[:1800]), flush=True)


if __name__ == "__main__":
    main()
