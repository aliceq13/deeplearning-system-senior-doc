#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bbox IoU 매칭 — OCR 예측 박스 ↔ 정답 박스 정렬(텍스트 영역 검출 평가용)."""


def iou(a, b):
    """a,b = [x1,y1,x2,y2]."""
    ix1, iy1 = max(a[0], b[0]), max(a[1], b[1])
    ix2, iy2 = min(a[2], b[2]), min(a[3], b[3])
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    inter = iw * ih
    if inter == 0:
        return 0.0
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (area_a + area_b - inter)


def greedy_match(gt_boxes, pred_boxes, thr=0.5):
    """IoU 내림차순 그리디 1:1 매칭.
    반환: pairs[(gi,pi)], unmatched_gt[gi], unmatched_pred[pi]."""
    cand = []
    for gi, g in enumerate(gt_boxes):
        for pi, p in enumerate(pred_boxes):
            v = iou(g, p)
            if v >= thr:
                cand.append((v, gi, pi))
    cand.sort(reverse=True)
    used_g, used_p, pairs = set(), set(), []
    for v, gi, pi in cand:
        if gi in used_g or pi in used_p:
            continue
        used_g.add(gi); used_p.add(pi); pairs.append((gi, pi))
    ug = [gi for gi in range(len(gt_boxes)) if gi not in used_g]
    up = [pi for pi in range(len(pred_boxes)) if pi not in used_p]
    return pairs, ug, up
