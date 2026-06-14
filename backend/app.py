#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FastAPI 오케스트레이터. 프론트(senior-finance-frontend)가 호출하는 검증 API.
실행: cd backend && pip install -r requirements.txt
      REVIEW_MODE=demo uvicorn app:app --host 0.0.0.0 --port 8080
엔드포인트:
  GET  /health
  GET  /api/review/demo          데모 ReviewResult(GPU 불필요)
  POST /api/review               이미지 업로드 → 파이프라인(real 모드, GPU 후) ; demo 모드면 데모 반환
"""
import os
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import pipeline

MODE = os.environ.get("REVIEW_MODE", "demo")  # demo | real

app = FastAPI(title="시니어 손글씨 금융 검증 API", version="0.1")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


# ---- 계약(ReviewResult) — DESIGN.md §3 / frontend lib/types.ts 와 동일 ----
class OcrField(BaseModel):
    id: int
    bbox: List[float]
    text: str
    data_type: int
    ocr_conf: float


class Issue(BaseModel):
    field_id: int
    type: str
    severity: str
    message: str
    fix: Optional[str] = None
    bbox: List[float]


class Summary(BaseModel):
    checked: int
    errors: int
    warnings: int


class ReviewResult(BaseModel):
    image_id: str
    image_url: str
    width: int
    height: int
    fields: List[OcrField]
    issues: List[Issue]
    summary: Summary


@app.on_event("startup")
def _warmup():
    """real 모드: 시작 시 YOLO·OCR·Qwen 미리 로딩(첫 업로드도 빠르게)."""
    if MODE != "real":
        return
    import glob
    cand = glob.glob(pipeline.BASE + "/*/01.원천데이터/*/*.png")
    sample = cand[0] if cand else None
    if sample:
        try:
            print("[startup] real 모델 워밍업 시작...", flush=True)
            pipeline.real_review(sample)
            print("[startup] 워밍업 완료 — 업로드 준비됨", flush=True)
        except Exception as e:
            print("[startup] 워밍업 실패(요청 시 로딩):", type(e).__name__, e, flush=True)


@app.get("/health")
def health():
    return {"status": "ok", "mode": MODE}


@app.get("/api/review/demo", response_model=ReviewResult)
def review_demo():
    return pipeline.demo_review(inject=True)


@app.post("/api/review", response_model=ReviewResult)
async def review(image: UploadFile = File(None)):
    if MODE == "real":
        import tempfile, shutil
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            shutil.copyfileobj(image.file, tmp)
            path = tmp.name
        return pipeline.real_review(path, device=os.environ.get("REVIEW_DEVICE", "0"))
    # demo 모드: 업로드 무시하고 데모 결과(프론트 연동 시연)
    return pipeline.demo_review(inject=True)
