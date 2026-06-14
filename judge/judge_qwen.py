#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Qwen3-8B 판단자 (vLLM OpenAI 호환 서버). GPU 학습 종료 후 사용.
서버 기동: CUDA_VISIBLE_DEVICES=<빈GPU> vllm serve Qwen/Qwen3-8B --port 8000
ablation: python3 ablation.py --eval eval_set.jsonl --judge qwen
환경변수: QWEN_BASE_URL(기본 http://localhost:8000/v1), QWEN_MODEL(기본 Qwen/Qwen3-8B)
"""
import os, json
from prompts import build_messages, ISSUE_SCHEMA, ISSUE_TYPES

_BASE = os.environ.get("QWEN_BASE_URL", "http://localhost:8000/v1")
_MODEL = os.environ.get("QWEN_MODEL", "Qwen/Qwen3-8B")
_client = None


def _get_client():
    global _client
    if _client is None:
        try:
            from openai import OpenAI
        except ImportError as e:
            raise RuntimeError("pip install openai 필요") from e
        _client = OpenAI(base_url=_BASE, api_key="EMPTY")
    return _client


def qwen_judge(view, mode):
    """rule_judge와 동일 시그니처. 예측 이슈 [{field_id,type}] 반환."""
    cli = _get_client()
    try:
        resp = cli.chat.completions.create(
            model=_MODEL,
            messages=build_messages(view, mode),
            temperature=0.0,
            max_tokens=1024,
            extra_body={"guided_json": ISSUE_SCHEMA, "guided_decoding_backend": "outlines"},
        )
        data = json.loads(resp.choices[0].message.content)
    except Exception as e:
        # 서버 미기동/파싱 실패 시 빈 예측 + 경고(하네스가 죽지 않게)
        print(f"[qwen_judge 경고] {type(e).__name__}: {e}")
        return []
    out = []
    valid_ids = {v["id"] for v in view}
    for it in data.get("issues", []):
        if it.get("type") in ISSUE_TYPES and it.get("field_id") in valid_ids:
            out.append({"field_id": it["field_id"], "type": it["type"]})
    return out
