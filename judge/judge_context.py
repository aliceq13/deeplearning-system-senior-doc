#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LLM 비정형/맥락 검출 (역할 분해의 'LLM 몫').
규칙·KB·템플릿이 *미리 정의된* 오류(형식·주소·빈칸)를 맡는 동안, LLM은 *규칙으로 못 정하는* 것을 본다:
  - 교차/의미 모순  (예: 같은 사람의 이름이 두 군데 다름)
  - 상식 위반        (미래 날짜, 비정상적 금액)
  - 서로 모순되는 값
출력 type = "context_warning" (severity=warning). 어르신용 안내문도 LLM이 생성.
재사용: judge_qwen_hf 의 모델 로더(_load)·생성(_gen)·id 파서(_coerce_id).
"""
import re, json
import judge_qwen_hf as JQ

SYS = (
    "너는 한국 금융 서류 검토 도우미다. 손으로 쓴 칸들(칸이름: 값)을 본다. 오늘은 2026년이다.\n"
    "다음 '형식·논리 이상'을 찾아 어르신께 쉽게 설명하라:\n"
    "1) [형식] 번호 칸(주민등록번호·계좌번호·전화번호·금액)에 한글/영문 글자나 이상한 기호가 섞임\n"
    "2) [논리] 사람 이름 칸의 값이 서로 다름 (예: 예금주 '김성천' vs 신청인 '이승복')\n"
    "3) [논리] 날짜가 2026년보다 미래\n"
    "4) [논리] 금액이 터무니없이 큼\n"
    "★절대 규칙: 주소·지역·시/도·시/군/구·동·읍·면은 보지도 언급하지도 마라(다른 모듈 담당). 빈칸 누락도 무시하라.\n"
    "정말 확실한 것만, 없으면 issues 는 빈 배열. 출력은 JSON 하나만:\n"
    '{"issues":[{"field_id":정수, "kind":"형식|논리", "message":"무엇이·왜 이상한지 쉬운 말", "fix":"무엇을 확인할지"}]}'
)

# 주소/지역 추론은 KB(다른 모듈) 몫 → LLM이 끼어든 경고는 버린다(역할 분해 유지).
_REGION_KW = ("주소", "지역", "속하", "시도", "시·도", "시군구", "시·군", "광역시", "특별시",
              "도에", "읍", "면", "동에", "구로", "시에")


def _parse_ctx(text, valid):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).replace("```json", "").replace("```", "")
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        return []
    try:
        data = json.loads(m.group(0))
    except Exception:
        data = {"issues": []}
        for obj in re.findall(r"\{[^{}]*\}", m.group(0)):
            try:
                data["issues"].append(json.loads(obj))
            except Exception:
                pass
    out, seen = [], set()
    for it in data.get("issues", []):
        if not isinstance(it, dict):
            continue
        fid = JQ._coerce_id(it.get("field_id"))
        if fid is None or fid not in valid or fid in seen:
            continue
        seen.add(fid)
        out.append({"field_id": fid, "type": "context_warning", "kind": str(it.get("kind") or ""),
                    "message": str(it.get("message") or "확인이 필요한 내용이 있어요."),
                    "fix": str(it.get("fix") or "내용을 다시 확인해 주세요.")})
    return out


def context_review(fields):
    """fields:[{id,text,...}] → [{field_id,type:'context_warning',message,fix}] (LLM)."""
    # 주소 토큰(시/도/군/구/읍/면/리/로/길)은 KB가 보는 영역 → LLM 입력에서 제외해 노이즈 감소(라벨 있으면 유지)
    _ADDR = ("시", "도", "군", "구", "읍", "면", "리", "로", "길")
    items = [f for f in fields if str(f.get("text", "")).strip()
             and not (str(f.get("text", "")).strip().endswith(_ADDR) and not f.get("label"))]
    if not items:
        return []
    def _line(f):
        lab = str(f.get("label", "")).strip()
        return f'[{f["id"]}] {lab + ": " if lab else ""}"{f["text"]}"'
    lines = "\n".join(_line(f) for f in items)
    JQ._load()
    txt = JQ._gen([{"role": "system", "content": SYS},
                   {"role": "user", "content": "손으로 쓴 칸들:\n" + lines}])
    issues = _parse_ctx(txt, {f["id"] for f in items})
    # 주소/지역 추론은 KB가 담당 → LLM이 끼어든 경고는 버린다(역할 분해 유지)
    issues = [i for i in issues if not any(k in i["message"] for k in _REGION_KW)]
    # 중복 제거: 같은 메시지 + 괄호 속 값 집합이 같으면 동일 이슈(예: 이름 불일치를 두 필드가 각각 보고)
    seen, seen_sig, uniq = set(), set(), []
    for i in issues:
        sig = tuple(sorted(set(re.findall(r"[(（]([^()（）]+)[)）]", i["message"]))))
        if i["message"] in seen or (sig and sig in seen_sig):
            continue
        seen.add(i["message"])
        if sig:
            seen_sig.add(sig)
        uniq.append(i)
    return uniq


if __name__ == "__main__":   # 단독 점검(데이터셋 라벨 없이 손쉽게)
    demo = [{"id": 1, "text": "김성천"}, {"id": 2, "text": "이승복"},
            {"id": 3, "text": "경상남도"}, {"id": 4, "text": "1,000,000"}]
    print(context_review(demo))
