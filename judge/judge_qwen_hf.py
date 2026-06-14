#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""최신 Qwen 판단자 (transformers 직접). 기본 Qwen3.5-9B(멀티모달, 텍스트-only로 사용).
rule_judge와 동일 시그니처. vllm 불필요.
환경변수: QWEN_MODEL(기본 Qwen/Qwen3.5-9B), QWEN_DEVICE(기본 cuda:0), HF_HOME 권장.
모델 로드 실패 시 호출측에서 Qwen/Qwen3-8B 로 폴백 가능(QWEN_MODEL 지정).
"""
import os, re, json
from prompts import build_messages, ISSUE_TYPES

_MODEL = os.environ.get("QWEN_MODEL", "Qwen/Qwen3.5-9B")
_DEVICE = os.environ.get("QWEN_DEVICE", "cuda:0")
_tok = None
_model = None


def _load():
    global _tok, _model
    if _model is not None:
        return
    import torch
    from transformers import AutoTokenizer
    _tok = AutoTokenizer.from_pretrained(_MODEL, trust_remote_code=True)
    errs = []
    # 멀티모달(Qwen3.5) → 일반 CausalLM 순으로 시도. 텍스트-only라 생성은 tokenizer 경로 사용.
    for loader in ("AutoModelForImageTextToText", "AutoModelForCausalLM"):
        try:
            import transformers as T
            cls = getattr(T, loader)
            _model = cls.from_pretrained(_MODEL, dtype=torch.bfloat16,
                                         trust_remote_code=True).to(_DEVICE).eval()
            print(f"[judge_qwen_hf] loaded {_MODEL} via {loader}", flush=True)
            return
        except Exception as e:
            errs.append(f"{loader}: {type(e).__name__}: {e}")
    raise RuntimeError(f"{_MODEL} 로드 실패:\n" + "\n".join(errs))


def _gen(messages):
    import torch
    try:
        prompt = _tok.apply_chat_template(messages, tokenize=False,
                                          add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        prompt = _tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = _tok(prompt, return_tensors="pt").to(_DEVICE)
    with torch.no_grad():
        out = _model.generate(**inputs, max_new_tokens=384, do_sample=False,
                              pad_token_id=(_tok.pad_token_id or _tok.eos_token_id))
    return _tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)


def _coerce_id(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, str):
        m = re.search(r"\d+", v)
        return int(m.group()) if m else None
    return None


def _parse(text, valid_ids):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    text = text.replace("```json", "").replace("```", "")
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        return []
    raw = m.group(0)
    try:
        data = json.loads(raw)
    except Exception:
        # 잘린 JSON 복구 시도: issues 배열의 완결된 객체만 추출
        data = {"issues": []}
        for obj in re.findall(r"\{[^{}]*\}", raw):
            try:
                data["issues"].append(json.loads(obj))
            except Exception:
                pass
    out, seen = [], set()
    for it in data.get("issues", []):
        if not isinstance(it, dict):
            continue
        t = it.get("type") or it.get("issue_type")
        fid = _coerce_id(it.get("field_id"))
        if t in ISSUE_TYPES and fid in valid_ids and (fid, t) not in seen:
            seen.add((fid, t))
            out.append({"field_id": fid, "type": t})
    return out


def qwen_judge(view, mode):
    _load()
    return _parse(_gen(build_messages(view, mode)), {v["id"] for v in view})
