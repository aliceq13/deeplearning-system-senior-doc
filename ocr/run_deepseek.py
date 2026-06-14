#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stage2: 영역 크롭 → DeepSeek-OCR 인식 → eval_cer 입력 JSON 생성.
GPU 필요(학습 종료 후). 지금은 --mock 으로 plumbing만 검증(pred=정답 → CER 0 기대).
모델: deepseek-ai/DeepSeek-OCR (transformers, trust_remote_code, flash_attention_2, bf16).
사용:
  python3 run_deepseek.py --mock --n 20 --out ocr_mock.json     # GPU 없이 plumbing 검증
  python3 run_deepseek.py --n 200 --device 4 --out ocr_results.json   # 실제(학습 종료 후)
"""
import os, json, glob, argparse, random
from PIL import Image

ROOT = "/data1/vailab02_dir/deeplearning_system/025.OCR 데이터(금융 및 물류)/01-1.정식개방데이터"
VAL_IMG = ROOT + "/Validation/01.원천데이터"
VAL_LAB = ROOT + "/Validation/02.라벨링데이터"


def poly_bbox(b):
    return [min(b["x"]), min(b["y"]), max(b["x"]), max(b["y"])]


def load_pairs(n, seed=0):
    """(이미지경로, [{bbox,text}]) 리스트."""
    pairs = []
    for ld in sorted(glob.glob(VAL_LAB + "/VL_금융_*")):
        cat = os.path.basename(ld)[len("VL_금융_"):]
        idir = f"{VAL_IMG}/VS_금융_{cat}"
        for jf in glob.glob(ld + "/*.json"):
            ident = os.path.splitext(os.path.basename(jf))[0]
            img = f"{idir}/{ident}.png"
            if os.path.exists(img):
                pairs.append((jf, img))
    random.Random(seed).shuffle(pairs)
    return pairs[:n]


def gt_boxes(jf):
    d = json.load(open(jf, encoding="utf-8"))
    return [{"bbox": poly_bbox(b), "text": str(b.get("data", ""))} for b in d["bbox"]]


def load_model(device):
    import torch
    from transformers import AutoModel, AutoTokenizer
    name = os.environ.get("DEEPSEEK_OCR", "deepseek-ai/DeepSeek-OCR")
    tok = AutoTokenizer.from_pretrained(name, trust_remote_code=True)
    # flash_attention_2 우선, 실패 시 eager로 fallback(flash-attn 미설치 환경 대응)
    last = None
    for attn in ("flash_attention_2", "eager"):
        try:
            model = AutoModel.from_pretrained(name, trust_remote_code=True,
                                              _attn_implementation=attn,
                                              torch_dtype=torch.bfloat16)
            print(f"[run_deepseek] loaded with attn={attn}", flush=True)
            return tok, model.eval().to(f"cuda:{device}")
        except Exception as e:
            print(f"[run_deepseek] attn={attn} 실패: {type(e).__name__}: {e}", flush=True)
            last = e
    raise last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--device", default="0")
    ap.add_argument("--out", default="ocr_results.json")
    ap.add_argument("--mock", action="store_true", help="OCR 대신 정답 텍스트 사용(plumbing 검증)")
    a = ap.parse_args()

    pairs = load_pairs(a.n)
    tok = model = None
    if not a.mock:
        tok, model = load_model(a.device)
    tmp = "/tmp/ocr_crops"; os.makedirs(tmp, exist_ok=True)

    items = []
    for jf, img in pairs:
        gt = gt_boxes(jf)
        if a.mock:
            pred = [dict(g) for g in gt]            # 완벽 OCR 가정
        else:
            im = Image.open(img).convert("RGB")
            pred = []
            for k, g in enumerate(gt):
                crop = im.crop(g["bbox"])
                cp = f"{tmp}/c{k}.png"; crop.save(cp)
                txt = model.infer(tok, prompt="<image>\nFree OCR.", image_file=cp,
                                  output_path=tmp, base_size=640, image_size=640,
                                  crop_mode=False, save_results=False, eval_mode=True)
                pred.append({"bbox": g["bbox"], "text": str(txt).strip()})
        items.append({"gt": gt, "pred": pred})
    json.dump({"items": items}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"저장: {a.out}  ({len(items)} 이미지, mock={a.mock})")


if __name__ == "__main__":
    main()
