#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""문자 오류율(CER) — 손글씨 OCR 평가 지표."""


def levenshtein(a, b):
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def cer(ref, hyp):
    """단일 문자열 CER = edit_distance / max(1, len(ref))."""
    return levenshtein(ref, hyp) / max(1, len(ref))


def corpus_cer(refs, hyps):
    """코퍼스 CER = 총 편집거리 / 총 정답 문자수 (표준 집계)."""
    tot_e = sum(levenshtein(r, h) for r, h in zip(refs, hyps))
    tot_n = sum(max(1, len(r)) for r in refs)
    return tot_e / tot_n
