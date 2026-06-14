# -*- coding: utf-8 -*-
"""ReviewResult(/tmp/j2_result.json) -> bbox 표시 데모 이미지.
이름 불일치는 두 이름(예금주명+신청인) 모두 박스. 폼-only + 범례 합성본 둘 다 저장."""
import json
from PIL import Image, ImageDraw, ImageFont
NB="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
NR="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
NAME_PARTNER=[1088,943,1209,992]   # 예금주명 '김성천'(이름 불일치 시 함께)
r=json.load(open("/tmp/j2_result.json")); im=Image.open("demo_docs/jesingo2.jpg").convert("RGB"); W,H=im.size
def cat(it):
    t=it["type"]; m=it["message"]
    if t=="region_conflict": return ("주소 모순",(150,40,165))
    if t=="missing_required": return ("빈칸 누락",(208,40,40))
    if ("계좌" in m) or ("영문" in m): return ("형식 오류",(222,128,18))
    return ("이름 불일치",(28,86,182))
def is_name(it): return ("이름" in it["message"]) and ("다릅" in it["message"])
issues=sorted(r["issues"], key=lambda it:(it["bbox"][1], it["bbox"][0]))
dr=ImageDraw.Draw(im); fbig=ImageFont.truetype(NB,40)
def badge(b,i,c):
    b=[int(x) for x in b]; dr.rectangle(b,outline=c,width=10)
    dr.ellipse([b[0]-25,b[1]-25,b[0]+25,b[1]+25],fill=c,outline="white",width=4)
    dr.text((b[0],b[1]-1),str(i),fill="white",font=fbig,anchor="mm")
items=[]
for i,it in enumerate(issues,1):
    name,c=cat(it); badge(it["bbox"],i,c)
    if is_name(it): badge(NAME_PARTNER,i,c)
    items.append((i,name,c,it["message"]))
im.save("demo_docs/jesingo2_form.png"); print("form",im.size)
ih=1180; iw=int(W*ih/H); im2=im.resize((iw,ih),Image.LANCZOS)
lw=700; cv=Image.new("RGB",(iw+lw,ih),(255,255,255)); cv.paste(im2,(0,0))
d=ImageDraw.Draw(cv); ft=ImageFont.truetype(NB,34); fb=ImageFont.truetype(NB,25); fm=ImageFont.truetype(NR,22)
err=sum(1 for it in issues if it["severity"]=="error"); ox=iw+34
d.text((ox,28),"AI 검토 결과",font=ft,fill=(18,25,42))
d.text((ox,74),"수정 필요 %d곳 · 검토 필요 %d곳  (총 %d)"%(err,len(issues)-err,len(issues)),font=fm,fill=(100,108,120))
def wrap(t,f,mw):
    out,cur="",""
    for ch in t:
        if d.textlength(cur+ch,font=f)<=mw: cur+=ch
        else: out+=cur+"\n"; cur=ch
    return out+cur
y=128
for i,name,c,msg in items:
    d.ellipse([ox,y,ox+36,y+36],fill=c,outline="white",width=2); d.text((ox+18,y+17),str(i),fill="white",font=fb,anchor="mm")
    d.text((ox+50,y+3),name,font=fb,fill=c); wy=y+40
    for line in wrap(msg,fm,lw-90).split("\n"):
        d.text((ox+50,wy),line,font=fm,fill=(40,46,58)); wy+=30
    y=wy+18
d.text((ox,ih-40),"YOLO·ko-TrOCR·규칙·KB·LLM 실모델 · 각 오류를 잘하는 도구가",font=ImageFont.truetype(NR,19),fill=(140,146,158))
cv.save("demo_docs/jesingo2_review.png"); print("review",cv.size)
