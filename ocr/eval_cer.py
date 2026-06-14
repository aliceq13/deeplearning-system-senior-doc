#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stage2 OCR 평가: 정답 박스↔OCR 예측을 IoU 매칭 후 CER + 검출 F1@IoU 산출.
입력 JSON 형식: {"items":[{"gt":[{"bbox":[x1,y1,x2,y2],"text":"..."}], "pred":[{bbox,text}]}]}
사용:
  python3 eval_cer.py --pred ocr_results.json --iou 0.5
  python3 eval_cer.py --selftest        # GPU 없이 하네스 자체검증
"""
import json, argparse
from cer import corpus_cer, cer
from match import iou, greedy_match


def evaluate(items, iou_thr=0.5):
    refs, hyps = [], []
    n_tp = n_fp = n_fn = 0
    for it in items:
        gt, pred = it["gt"], it["pred"]
        pairs, ug, up = greedy_match([g["bbox"] for g in gt], [p["bbox"] for p in pred], iou_thr)
        for gi, pi in pairs:
            refs.append(gt[gi]["text"]); hyps.append(pred[pi]["text"])
        n_tp += len(pairs); n_fn += len(ug); n_fp += len(up)
    P = n_tp / (n_tp + n_fp) if n_tp + n_fp else 0.0
    R = n_tp / (n_tp + n_fn) if n_tp + n_fn else 0.0
    F = 2 * P * R / (P + R) if P + R else 0.0
    return {
        "CER": round(corpus_cer(refs, hyps), 4) if refs else None,
        "detF1@IoU": round(F, 4), "detP": round(P, 4), "detR": round(R, 4),
        "matched": n_tp, "missed_gt": n_fn, "spurious_pred": n_fp,
    }


def selftest():
    gt = [{"bbox": [0, 0, 100, 30], "text": "부산광역시"},
          {"bbox": [0, 40, 100, 70], "text": "890354-98-445488"},
          {"bbox": [0, 80, 60, 110], "text": "반가인"}]
    # 1) 완벽: pred=gt → CER 0, F1 1
    perfect = [{"items": [{"gt": gt, "pred": [dict(x) for x in gt]}]}][0]["items"]
    # 2) 오인식: 한 글자 변경 + 박스 약간 이동 → CER>0, 여전히 매칭
    pred2 = [{"bbox": [2, 1, 101, 31], "text": "부산광역시"},
             {"bbox": [0, 41, 100, 71], "text": "890354-98-445X88"},
             {"bbox": [0, 80, 60, 110], "text": "반가인"}]
    # 3) 검출 누락: pred에서 1개 빠짐
    pred3 = [dict(gt[0]), dict(gt[2])]
    print("[selftest1 완벽]      ", evaluate(perfect, 0.5), "→ CER=0, detF1=1 기대")
    print("[selftest2 1글자오인식]", evaluate([{"gt": gt, "pred": pred2}], 0.5), "→ CER>0, detF1=1 기대")
    print("[selftest3 1개누락]    ", evaluate([{"gt": gt, "pred": pred3}], 0.5), "→ detR<1 기대")
    print("[cer 단위테스트] cer('서울','서울시')=", round(cer("서울", "서울시"), 3),
          " iou 동일박스=", iou([0, 0, 10, 10], [0, 0, 10, 10]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred")
    ap.add_argument("--iou", type=float, default=0.5)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest(); return
    items = json.load(open(a.pred, encoding="utf-8"))["items"]
    print(json.dumps(evaluate(items, a.iou), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
