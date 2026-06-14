#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stage3 핵심 Ablation: 판단자 입력 (a)텍스트만 vs (b)텍스트+위치 비교.
오류 검출 Precision/Recall/F1 (전체 + 오류유형별). GPU 불필요(규칙 baseline).
사용: python3 ablation.py --eval eval_set.jsonl [--judge rule]
나중에 --judge qwen 으로 Qwen3-8B 판단자 교체 예정.
"""
import json, argparse, collections
from judge_rule import build_view, rule_judge

TYPES = ["missing_required", "format_error", "region_conflict"]


def score(samples, judge_fn):
    res = {}
    for mode in ("text_only", "with_position"):
        tp, fp, fn = collections.Counter(), collections.Counter(), collections.Counter()
        for s in samples:
            gt = set((i["field_id"], i["type"]) for i in s["gt_issues"])
            pred = set((i["field_id"], i["type"]) for i in judge_fn(build_view(s, mode), mode))
            for p in pred:
                (tp if p in gt else fp)[p[1]] += 1
            for g in gt - pred:
                fn[g[1]] += 1
        res[mode] = (tp, fp, fn)
    return res


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval", default="eval_set.jsonl")
    ap.add_argument("--judge", default="rule", choices=["rule", "qwen", "qwen_hf"])
    ap.add_argument("--limit", type=int, default=0, help="variant별 최대 샘플 수(0=전체)")
    ap.add_argument("--region-kb", action="store_true",
                    help="판단자 출력의 region_conflict를 KB 검출로 대체")
    ap.add_argument("--hybrid", action="store_true",
                    help="최종 하이브리드: LLM(missing) + 규칙(format) + KB(region). JUDGE_HYBRID=1 권장")
    a = ap.parse_args()
    samples = [json.loads(l) for l in open(a.eval, encoding="utf-8")]
    if a.limit > 0:
        import collections as _c
        cap = _c.Counter(); sub = []
        for s in samples:
            if cap[s["variant"]] < a.limit:
                sub.append(s); cap[s["variant"]] += 1
        samples = sub
    judge_fn = rule_judge
    if a.judge == "qwen":
        from judge_qwen import qwen_judge      # vLLM 서버 필요
        judge_fn = qwen_judge
    elif a.judge == "qwen_hf":
        from judge_qwen_hf import qwen_judge   # transformers 직접(GPU)
        judge_fn = qwen_judge

    if a.hybrid:                               # 최종: LLM(missing) + 규칙(format) + KB(region)
        import region as RG
        from judge_rule import rule_judge as _rule
        base_fn = judge_fn
        def judge_fn(view, mode, _b=base_fn):
            out = [i for i in _b(view, mode) if i["type"] == "missing_required"]  # LLM: 누락만
            out += [i for i in _rule(view, mode) if i["type"] == "format_error"]  # 규칙: 형식
            out += RG.region_conflict_check(view)                                # KB: 주소
            return out
    elif a.region_kb:                          # region만 KB로 대체
        import region as RG
        base_fn = judge_fn
        def judge_fn(view, mode, _b=base_fn):
            out = [i for i in _b(view, mode) if i["type"] != "region_conflict"]
            out += RG.region_conflict_check(view)
            return out

    res = score(samples, judge_fn)
    tag = a.judge + ("+hybrid" if a.hybrid else ("+kb" if a.region_kb else ""))
    print(f"평가셋 {len(samples)}샘플 | 판단자={tag}")
    print(f"{'mode':14s} | {'overall P/R/F1':24s} | 유형별 Recall(missing/format/region)")
    for mode in ("text_only", "with_position"):
        tp, fp, fn = res[mode]
        P, R, F = prf(sum(tp.values()), sum(fp.values()), sum(fn.values()))
        rec = []
        for t in TYPES:
            _, r, _ = prf(tp[t], fp[t], fn[t])
            rec.append(f"{r:.3f}")
        print(f"{mode:14s} | P={P:.3f} R={R:.3f} F1={F:.3f}    | {' / '.join(rec)}")
    print("\n[유형별 상세]")
    for mode in ("text_only", "with_position"):
        tp, fp, fn = res[mode]
        print(f"  -- {mode} --")
        for t in TYPES:
            p, r, f = prf(tp[t], fp[t], fn[t])
            print(f"     {t:16s} P={p:.3f} R={r:.3f} F1={f:.3f}  (tp{tp[t]} fp{fp[t]} fn{fn[t]})")


if __name__ == "__main__":
    main()
