#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""실제 파이프라인 진단: jesingo.png → YOLO 탐지 → ko-TrOCR 인식 → template/region 검출.
(Qwen 없이 OCR·규칙·KB만; 진짜 추론이 무엇을 읽고 무엇을 잡는지 확인)"""
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE,"..","judge"))
sys.path.insert(0, os.path.join(HERE,"..","ocr"))
import pipeline, region
from ultralytics import YOLO

IMG=os.path.join(HERE,"demo_docs","jesingo.png")
m=YOLO(pipeline.BEST_PT)
r=m.predict(IMG, imgsz=1280, conf=0.25, verbose=False)[0]
H,W=r.orig_shape
pred=[[float(v) for v in b] for b in r.boxes.xyxy.cpu().numpy()]
order=sorted(range(len(pred)), key=lambda i:(pred[i][1],pred[i][0]))
pred=[pred[i] for i in order]
print(f"image {W}x{H} · YOLO {len(pred)} boxes")

texts=pipeline._ocr_boxes(IMG, pred, device="cuda:0")
print("\n=== OCR (ko-TrOCR) per box ===")
for i,(b,t) in enumerate(zip(pred,texts)):
    print(f"{i:2d}  '{t}'  dt={pipeline._infer_dtype(t)}  bbox={[int(x) for x in b]}")

print("\n=== template_missing (빈칸 검출) ===")
miss=pipeline.template_missing(pred,W,H)
print("detected missing slots:", len(miss))
for mm in miss: print("  ", mm)

print("\n=== region (행 단위 + 광역시 자치구 검증) ===")
fields=[{"id":i+1,"text":texts[i],"bbox":[int(x) for x in pred[i]]} for i in range(len(texts))]
gi=region.region_conflict_grouped(fields)
print("region_conflict_grouped:", gi)
for it in gi:
    f=fields[it["field_id"]-1]; print("   →", f["text"])
print("\nDONE")
