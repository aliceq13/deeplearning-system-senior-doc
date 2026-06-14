#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""규칙기반 baseline 판단자 (GPU 불필요, 지금 동작). Qwen3-8B 판단자의 대조군/하네스 검증용.
입력 뷰 2종:
  - text_only      : 빈 칸 제외 + 위치(bbox) 제외  → '빈 칸 누락'을 알 수 없음
  - with_position  : 모든 칸 포함(빈 칸도) + 위치   → 빈 박스로 누락 감지 가능
오류 3종: missing_required / format_error / region_conflict.
region_conflict는 검증된 행정구역 KB(region.py, 228 시군구)로 시/도↔시군구 불일치를 판정.
"""
import region as RG  # 검증된 한국 행정구역 지식기반
ALLOWED_NUM = set("0123456789-.,/ ")


def build_view(sample, mode):
    """판단자가 실제로 보는 입력을 만든다."""
    fields = sample["fields"]
    if mode == "text_only":
        return [{"id": f["id"], "text": f["text"], "data_type": f["data_type"]}
                for f in fields if f["text"] != ""]
    # with_position: 빈 칸도 포함, 위치 동봉
    return [{"id": f["id"], "text": f["text"], "data_type": f["data_type"], "bbox": f["bbox"]}
            for f in fields]


def rule_judge(view, mode):
    """예측 이슈 리스트 [{field_id, type}] 반환."""
    issues = []
    present = set(v["text"] for v in view if v.get("text"))
    for v in view:
        t = v.get("text", "")
        dt = v.get("data_type", 0)
        if t == "" and "bbox" in v:                       # 빈 칸(위치 뷰에서만 보임)
            issues.append({"field_id": v["id"], "type": "missing_required"})
            continue
        if dt == 2 and t and any(c not in ALLOWED_NUM for c in t):   # 숫자전용에 비숫자
            issues.append({"field_id": v["id"], "type": "format_error"})
    issues += RG.region_conflict_check(view)              # KB 기반 시도↔시군구 모순 검출
    return issues
