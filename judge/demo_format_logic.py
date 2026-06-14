# -*- coding: utf-8 -*-
import judge_context as JC
demo = [
    {"id":1,"label":"성명(예금주)","text":"김순자"},
    {"id":2,"label":"주민등록번호","text":"920101-12A4567"},   # 형식: 영문 A
    {"id":3,"label":"신청인 성명","text":"박민수"},            # 논리: 예금주와 다름
    {"id":4,"label":"청구금액","text":"9,999,999,999 원"},     # 논리: 금액 비정상
    {"id":5,"label":"신청일","text":"2030-05-18"},             # 논리: 미래 날짜
]
jes = [{"id":i+1,"text":t} for i,t in enumerate(
    ["김성천","601","연천읍","거제시","경상남도","여주시","영동로","138","경기도","19","11","2","8","대전광역시","영통구","영동로491","이승복"])]
print("=== DEMO(라벨, 형식+논리) ===")
for r in JC.context_review(demo): print(r["kind"], "|", r["message"])
print("=== JESINGO(값만, 안정성) ===")
for r in JC.context_review(jes): print(r["kind"], "|", r["message"])
print("DONE")
