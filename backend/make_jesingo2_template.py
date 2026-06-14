#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""제신고서 v2(jesingo2.jpg) 데모 템플릿: 계좌번호(문자=형식오류)·이름(불일치) 라벨 + 빈칸 슬롯.
templates.json 의 DEMO 항목을 이 폼으로 교체(이전 jesingo와 레이아웃 거의 동일하나 계좌번호가 '채워짐')."""
import os, json
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); W,H=1439,2034
IMG=os.path.join(HERE,"demo_docs","jesingo2.jpg")

# YOLO가 실제 탐지한 채워진 박스(diag2) + 라벨(LLM 형식·논리 판단용)
DET=[("계좌번호",[196,943,304,991]),   # ABCD (문자)
     ("예금주명",[1088,943,1209,992]), # 김성천
     ("계좌번호",[352,943,513,992]),   # - EFG (문자)
     (None,[943,1256,1011,1307]),(None,[769,1262,872,1306]),(None,[551,1263,669,1313]),
     (None,[361,1263,496,1308]),(None,[502,1323,609,1370]),(None,[744,1324,856,1370]),
     (None,[326,1326,424,1369]),(None,[521,1647,609,1696]),(None,[343,1647,481,1696]),
     (None,[648,1647,841,1696]),
     ("신청인 성명",[1079,1726,1179,1783])]  # 이승복
anchors=[]
for lab,b in DET:
    a={"bbox":[b[0]/W,b[1]/H,b[2]/W,b[3]/H]}
    if lab: a["label"]=lab
    anchors.append(a)

# 필수인데 비어 있는 칸(주민등록번호·전화번호) → 누락 (빈 '값 셀' 위치, 라벨 아님)
REQUIRED=[{"bbox":[0.730,0.802,0.885,0.838],"dt":2,"required":True,"name":"신청인_전화번호"},
          {"bbox":[0.235,0.843,0.650,0.866],"dt":3,"required":True,"name":"신청인_주민등록번호"}]

TJ=os.path.join(HERE,"templates.json")
t=json.load(open(TJ,encoding="utf-8"))
t.pop("DEMO_은행_예금주신고서",None)               # 이전 jesingo 데모 템플릿 제거(혼동 방지)
t["DEMO_은행_제신고서_v2"]={"anchors":anchors,"slots":REQUIRED}
json.dump(t,open(TJ,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("templates.json: DEMO_은행_제신고서_v2 (anchors=%d, labeled=%d, required=%d)"
      %(len(anchors),sum('label' in a for a in anchors),len(REQUIRED)))

im=Image.open(IMG).convert("RGB"); d=ImageDraw.Draw(im)
for a in anchors:
    x1,y1,x2,y2=a["bbox"]; c=(180,90,30) if a.get("label") else (30,160,90)
    d.rectangle([x1*W,y1*H,x2*W,y2*H],outline=c,width=5)
    if a.get("label"): d.text((x1*W+3,y1*H-16),a["label"],fill=(180,90,30))
for s in REQUIRED:
    x1,y1,x2,y2=s["bbox"]; d.rectangle([x1*W,y1*H,x2*W,y2*H],outline=(220,40,40),width=6)
    d.text((x1*W+4,y1*H-16),s["name"],fill=(220,40,40))
im.save(os.path.join(HERE,"demo_docs","_jesingo2_template.png")); print("overlay saved")
