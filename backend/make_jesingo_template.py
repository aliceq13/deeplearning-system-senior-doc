#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""제신고서(사용자 더미) 전용 템플릿 생성: anchors=YOLO가 잡은 채워진 필드, required=빈칸 슬롯.
templates.json 에 추가 + 검증 오버레이(anchors=초록, 빈칸 슬롯=빨강) 저장."""
import os, json
from PIL import Image, ImageDraw

HERE=os.path.dirname(os.path.abspath(__file__))
IMG=os.path.join(HERE,"demo_docs","jesingo.png")
W,H=1440,2018

# YOLO가 실제 탐지한 '채워진' 박스(diag 결과; 날짜 9~12 제외) → 폼 식별 anchors
FILLED=[[1086,941,1208,992],[943,1256,1007,1303],[768,1261,872,1304],[550,1261,685,1308],
        [358,1262,497,1304],[502,1320,608,1367],[746,1322,856,1367],[918,1323,984,1367],
        [326,1324,423,1368],[342,1646,480,1694],[521,1647,604,1695],[647,1647,840,1693],
        [1078,1725,1177,1779]]
anchors=[{"bbox":[b[0]/W,b[1]/H,b[2]/W,b[3]/H]} for b in FILLED]
# 이름 필드에 라벨 부여(LLM 형식·논리 판단용; 0=예금주명, 12=신청인 성명)
anchors[0]["label"]="예금주명"; anchors[12]["label"]="신청인 성명"

# 필수인데 비어 있는 칸(정규화 bbox, dt) → 누락으로 플래그
REQUIRED=[
    {"bbox":[0.130,0.463,0.500,0.492],"dt":3,"required":True,"name":"계좌번호"},
    {"bbox":[0.660,0.812,0.830,0.846],"dt":2,"required":True,"name":"신청인_전화번호"},
    {"bbox":[0.110,0.858,0.430,0.892],"dt":3,"required":True,"name":"신청인_주민등록번호"},
]

TJ=os.path.join(HERE,"templates.json")
t=json.load(open(TJ,encoding="utf-8"))
t["DEMO_은행_예금주신고서"]={"anchors":anchors,"slots":REQUIRED}
json.dump(t,open(TJ,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("templates.json 갱신: DEMO_은행_예금주신고서 (anchors=%d, required=%d)"%(len(anchors),len(REQUIRED)))

# 검증 오버레이
im=Image.open(IMG).convert("RGB"); d=ImageDraw.Draw(im)
for a in anchors:
    x1,y1,x2,y2=a["bbox"]; d.rectangle([x1*W,y1*H,x2*W,y2*H],outline=(30,160,90),width=5)
for s in REQUIRED:
    x1,y1,x2,y2=s["bbox"]; d.rectangle([x1*W,y1*H,x2*W,y2*H],outline=(220,40,40),width=6)
    d.text((x1*W+4,y1*H-16),s["name"],fill=(220,40,40))
im.save(os.path.join(HERE,"demo_docs","_jesingo_template.png")); print("overlay saved")
