#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YOLO26 손글씨 탐지 학습. 공유 GPU이므로 --device로 빈 GPU 명시 필수.
예: python3 train.py --data datasets/finance_smoke/data.yaml --model yolo26m.pt \
        --imgsz 1280 --epochs 30 --batch 16 --device 4 --name smoke
"""
import argparse
from ultralytics import YOLO


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--model", default="yolo26m.pt")
    ap.add_argument("--imgsz", type=int, default=1280)
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--device", default="0")        # 빈 GPU 번호
    ap.add_argument("--name", default="run")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--patience", type=int, default=20)
    ap.add_argument("--save-period", type=int, default=-1, help="N에폭마다 체크포인트 저장")
    a = ap.parse_args()

    model = YOLO(a.model)
    model.train(
        data=a.data,
        imgsz=a.imgsz,
        epochs=a.epochs,
        batch=a.batch,
        device=a.device,
        workers=a.workers,
        patience=a.patience,
        save_period=a.save_period,
        name=a.name,
        exist_ok=True,
        # 단일 클래스/문서 도메인: 회전·상하반전 비활성, 약한 색증강 유지
        fliplr=0.0, flipud=0.0, degrees=0.0,
        plots=True,
    )


if __name__ == "__main__":
    main()
