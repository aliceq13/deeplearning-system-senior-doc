#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Qwen3-8B 판단자 프롬프트/스키마. build_view(judge_rule)와 동일한 입력 뷰를 직렬화한다.
ablation의 text_only/with_position 차이는 view에 bbox 포함 여부로 이미 반영됨."""

ISSUE_TYPES = ["missing_required", "format_error", "region_conflict"]

# vLLM guided_json 용 JSON 스키마(구조화 출력 강제)
ISSUE_SCHEMA = {
    "type": "object",
    "properties": {
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "field_id": {"type": "integer"},
                    "type": {"type": "string", "enum": ISSUE_TYPES},
                    "severity": {"type": "string", "enum": ["error", "warning"]},
                    "message": {"type": "string"},
                    "fix": {"type": "string"},
                },
                "required": ["field_id", "type", "severity", "message"],
            },
        }
    },
    "required": ["issues"],
}

SYSTEM = (
    "당신은 손글씨 금융 서식의 오류를 찾는 검사기입니다. 칸 목록을 보고 오류만 JSON으로 출력하세요.\n"
    "오류 유형은 정확히 3가지:\n"
    "- missing_required: 칸이 비어 있음(내용 없음).\n"
    "- format_error: '숫자전용' 칸(글자종류2)에 숫자가 아닌 문자가 섞임.\n"
    "- region_conflict: 행정구역(시/도와 시/군/구)이 서로 모순.\n"
    "대부분의 칸은 정상입니다. 위 3가지에 '명백히' 해당하는 경우만 보고하고, 애매하면 보고하지 마세요. "
    "region_conflict는 한 주소에서 시/도와 시·군·구가 실제로 안 맞을 때 보고(예: '부산광역시'인데 '서산시'는 충남 소속이라 모순). 단순히 생소한 지명이라는 이유로는 보고 금지. "
    "format_error는 글자종류2(숫자전용) 칸에 숫자 아닌 문자가 섞인 경우만. "
    "반드시 아래 형식 그대로, 정수 field_id와 위 type만 사용. 설명·다른 키·마크다운 금지. "
    "문제 없으면 {\"issues\": []}.\n"
    '형식: {"issues": [{"field_id": <정수>, "type": "<위 셋 중 하나>"}]}'
)


# 하이브리드 프롬프트: format은 규칙, region은 KB가 결정적으로 처리하므로
# LLM은 '빈 칸 누락(missing_required)'만 전담 — 위치/맥락이 필요한 유일한 판단(과탐↓).
# JUDGE_HYBRID=1로 활성화. ablation은 --hybrid로 LLM(missing)+rule(format)+KB(region) 합성.
SYSTEM_HYBRID = (
    "당신은 손글씨 금융 서식에서 '필수 칸 누락'만 찾는 검사기입니다. 칸 목록을 보고 JSON으로 출력하세요.\n"
    "- missing_required: 칸이 '(빈 칸, 내용 없음)'으로 표시된 경우에만 보고. "
    "**내용이 조금이라도 있는 칸은 절대 보고 금지.**\n"
    "형식 오류·숫자 오류·주소 모순 등 다른 종류는 **절대 보고하지 마세요**(다른 모듈이 처리). "
    "오직 '(빈 칸, 내용 없음)' 표시가 있는 칸만 missing_required로 보고. 표시가 없으면 보고하지 마세요.\n"
    "정수 field_id만 사용. 설명·다른 키·마크다운 금지. 빈 칸이 없으면 {\"issues\": []}.\n"
    '형식: {"issues": [{"field_id": <정수>, "type": "missing_required"}]}'
)


def get_system():
    import os
    return SYSTEM_HYBRID if os.environ.get("JUDGE_HYBRID") else SYSTEM


def serialize_fields(view, with_pos):
    lines = []
    for v in view:
        dt = v.get("data_type")
        txt = v.get("text", "")
        if with_pos and txt == "":
            lines.append(f'칸 {v["id"]}: (빈 칸, 내용 없음)')
        else:
            lines.append(f'칸 {v["id"]}: 글자종류{dt}, 내용="{txt}"')
    return "\n".join(lines)


def build_messages(view, mode):
    with_pos = (mode == "with_position")
    head = ("아래는 한 금융 서식에서 인식한 칸 목록입니다"
            + ("('빈 칸'은 내용이 비어 있는 칸 = missing_required 후보)" if with_pos else "")
            + ".\n")
    user = head + serialize_fields(view, with_pos) + '\n\nJSON만 출력: {"issues":[...]}  /no_think'
    return [{"role": "system", "content": get_system()}, {"role": "user", "content": user}]
