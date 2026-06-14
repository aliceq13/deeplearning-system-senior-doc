#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한국 행정구역 지식기반 — region_conflict 판단 강화.
region_db.json = {시도: [시군구...]} (워크플로로 검증 생성).
- region_conflict_check(fields): 같은 서식 안 시/도와 시·군·구가 안 맞으면 검출(지리지식 룩업).
- random_conflict(rng): (province, 다른 시도 소속 district) 모순쌍 — 현실적 오류주입용.
"""
import json, os, random

_DB = None
_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "region_db.json")
PROV_SUFFIX = ("특별시", "광역시", "특별자치시", "특별자치도", "도")
DIST_SUFFIX = ("시", "군", "구")


def load_db(path=None):
    global _DB
    if _DB is None:
        _DB = json.load(open(path or _DB_PATH, encoding="utf-8"))
    return _DB


def reverse_map():
    """district -> set(provinces). 동명 시군구가 여러 도에 있을 수 있어 set."""
    rev = {}
    for prov, dists in load_db().items():
        for d in dists:
            rev.setdefault(d, set()).add(prov)
    return rev


def region_conflict_check(fields):
    """fields:[{id,text,...}] → [{field_id,type:'region_conflict'}]. (지식기반 룰)"""
    db = load_db()
    rev = reverse_map()
    provs = [f for f in fields if f.get("text") in db]      # 명시된 시/도
    issues = []
    for f in fields:
        t = f.get("text", "")
        if t and t not in db and t.endswith(DIST_SUFFIX) and t in rev:
            belongs = rev[t]                                 # 이 시군구가 속한 시도들
            if provs and all(p["text"] not in belongs for p in provs):
                issues.append({"field_id": f["id"], "type": "region_conflict"})
    return issues


def _cy(f):
    b=f.get("bbox")
    return (b[1]+b[3])/2.0 if b else 0.0

def _cx(f):
    b=f.get("bbox")
    return (b[0]+b[2])/2.0 if b else 0.0

def region_conflict_grouped(fields, row_tol=40):
    """실폼용: 주소 토큰을 '행(row)' 단위로 묶어 시·도 ↔ 시/군/구 일관성 검사.
    - 알려진 시군구가 같은 행의 시도에 안 속하면 모순.
    - 광역시/특별시 행에 그 시의 자치구 목록에 없는 '구' 토큰이 있으면 모순(예: 대전광역시+영통구).
    다중 주소 폼에서도 행 분리로 오탐을 막는다. fields:[{id,text,bbox}]."""
    db=load_db(); rev=reverse_map()
    metro={p:set(ds) for p,ds in db.items() if p.endswith(("광역시","특별시"))}
    items=[f for f in fields if f.get("text") and f.get("bbox")]
    rows=[]
    for f in sorted(items, key=_cy):
        cy=_cy(f); placed=False
        for r in rows:
            if abs(r["cy"]-cy) < row_tol:
                r["fs"].append(f); r["cy"]=sum(_cy(x) for x in r["fs"])/len(r["fs"]); placed=True; break
        if not placed: rows.append({"cy":cy,"fs":[f]})
    issues=[]
    for r in rows:
        provs=[(f["text"],_cx(f)) for f in r["fs"] if f.get("text") in db]
        if not provs: continue
        for f in r["fs"]:                                      # 각 시/군/구를 '같은 줄에서 가장 가까운 시도'와만 대조
            t=f.get("text","")
            if not t or t in db or not t.endswith(DIST_SUFFIX): continue
            pname=min(provs, key=lambda pp: abs(pp[1]-_cx(f)))[0]
            belongs=rev.get(t)
            if belongs:                                        # 알려진 시군구 → 소속 시도와 일치?
                if pname not in belongs:
                    issues.append({"field_id":f["id"],"type":"region_conflict"})
            elif t.endswith("구") and pname in metro:          # 미상 '구' + 광역시 → 자치구 목록 검증
                if t not in metro[pname]:
                    issues.append({"field_id":f["id"],"type":"region_conflict"})
    return issues


def random_conflict(rng):
    """(시도, 그 시도에 속하지 않는 시군구) 현실적 모순쌍 반환."""
    db = load_db()
    rev = reverse_map()
    provs = [p for p in db if db[p]]
    prov = rng.choice(provs)
    # prov에 속하지 않는 district 하나
    others = [d for d in rev if prov not in rev[d]]
    wrong = rng.choice(others) if others else None
    return prov, wrong


def real_district(prov, rng):
    """prov에 실제로 속한 시군구 하나(없으면 None)."""
    ds = load_db().get(prov, [])
    return rng.choice(ds) if ds else None
