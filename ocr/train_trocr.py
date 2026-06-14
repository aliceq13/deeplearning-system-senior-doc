#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한국어 손글씨 OCR 파인튜닝 — ddobokki/ko-trocr 를 우리 크롭(trocr_data)으로 학습.
실행(dsocr env): CUDA_VISIBLE_DEVICES=<G> HF_HOME=.../.hfcache \
  /home/vailab02/anaconda3/envs/dsocr/bin/python -u train_trocr.py --data trocr_data --epochs 5 --bs 24
"""
import os, sys, argparse
import torch
from PIL import Image
from torch.utils.data import Dataset
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cer import corpus_cer


class CropDS(Dataset):
    def __init__(self, root, tsv, proc, max_len=32):
        self.root, self.proc, self.max_len = root, proc, max_len
        self.rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(root, tsv), encoding="utf-8") if "\t" in l]

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        p, t = self.rows[i]
        img = Image.open(os.path.join(self.root, p)).convert("RGB")
        pv = self.proc(images=img, return_tensors="pt").pixel_values[0]
        ids = self.proc.tokenizer(t, padding="max_length", max_length=self.max_len,
                                  truncation=True).input_ids
        ids = [x if x != self.proc.tokenizer.pad_token_id else -100 for x in ids]
        return {"pixel_values": pv, "labels": torch.tensor(ids)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="trocr_data")
    ap.add_argument("--model", default="ddobokki/ko-trocr")
    ap.add_argument("--out", default="runs_trocr")
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--bs", type=int, default=24)
    a = ap.parse_args()
    from transformers import (VisionEncoderDecoderModel, TrOCRProcessor,
                              Seq2SeqTrainer, Seq2SeqTrainingArguments, default_data_collator)
    proc = TrOCRProcessor.from_pretrained(a.model)
    model = VisionEncoderDecoderModel.from_pretrained(a.model)
    tok = proc.tokenizer
    model.config.decoder_start_token_id = tok.cls_token_id or tok.bos_token_id or tok.pad_token_id
    model.config.pad_token_id = tok.pad_token_id
    model.config.vocab_size = model.config.decoder.vocab_size

    tr = CropDS(a.data, "train.tsv", proc)
    va = CropDS(a.data, "val.tsv", proc)

    import numpy as np

    def metrics(p):
        pred_ids = p.predictions[0] if isinstance(p.predictions, tuple) else p.predictions
        pred_ids = np.asarray(pred_ids)
        lab = np.asarray(p.label_ids)
        pad = tok.pad_token_id or 0
        # -100/음수 등 디코드 불가 토큰을 pad로 치환(OverflowError 방지)
        pred_ids = np.where((pred_ids < 0) | (pred_ids >= tok.vocab_size), pad, pred_ids)
        lab = np.where((lab < 0) | (lab >= tok.vocab_size), pad, lab)
        pred = tok.batch_decode(pred_ids, skip_special_tokens=True)
        ref = tok.batch_decode(lab, skip_special_tokens=True)
        norm = lambda s: "".join(s.split())
        return {"cer": round(corpus_cer([norm(r) for r in ref], [norm(h) for h in pred]), 4)}

    args = Seq2SeqTrainingArguments(
        output_dir=a.out, per_device_train_batch_size=a.bs, per_device_eval_batch_size=a.bs,
        num_train_epochs=a.epochs, eval_strategy="epoch", save_strategy="epoch",
        predict_with_generate=True, generation_max_length=32, bf16=True,
        logging_steps=50, save_total_limit=2, load_best_model_at_end=True,
        metric_for_best_model="cer", greater_is_better=False, report_to=[],
        dataloader_num_workers=8)
    Seq2SeqTrainer(model=model, args=args, train_dataset=tr, eval_dataset=va,
                   data_collator=default_data_collator, compute_metrics=metrics).train()
    model.save_pretrained(os.path.join(a.out, "best"))
    proc.save_pretrained(os.path.join(a.out, "best"))
    print("saved", os.path.join(a.out, "best"))


if __name__ == "__main__":
    main()
