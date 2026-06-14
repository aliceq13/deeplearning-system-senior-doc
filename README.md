# 시니어 친화 손글씨 금융 서류 자동 검토 시스템 (딥러닝시스템 10조)

고령층이 **손으로 작성한 은행 서식**을 사진으로 올리면, **빈칸 누락·형식 오류·주소 모순·이름 불일치**를 자동 검출해 큰 글씨와 음성으로 안내한다.

> 설계 원칙 — **역할 분해**: 한 모델에 다 시키지 않고 *찾기(YOLO) · 읽기(ko-TrOCR) · 판단(규칙·사전·템플릿·경량 LLM)* 으로 나눠, 각 단계가 잘하는 일만 한다.

## 파이프라인

```
[서류 사진]
 └─① YOLO26m        손글씨 위치(bbox) 탐지
 └─② ko-TrOCR       각 칸 손글씨 → 텍스트 (도메인 파인튜닝)
 └─③ 판단자          형식=규칙 · 주소=행정구역 KB(228 시군구) · 빈칸=서식 템플릿 · 비정형/맥락=Qwen3.5-9B
 └─④ 시니어 UI       빨강(수정)/노랑(검토) 하이라이트 + 존칭 + 음성(TTS)
```

## 디렉토리

| 폴더 | 내용 |
|---|---|
| `yolo_handwriting/` | ① 손글씨 탐지 — 데이터셋 빌드·학습·평가 |
| `ocr/` | ② OCR — ko-TrOCR 파인튜닝·CER 평가·엔진 비교 러너 |
| `judge/` | ③ 판단자 — 규칙·행정구역 KB·오류주입 평가셋·ablation |
| `backend/` | FastAPI 오케스트레이터 (①②③ 실행, ReviewResult JSON 반환) |
| `frontend/` | Next.js 시니어 UX (큰 글씨·색·아이콘·TTS) |
| `DESIGN.md` | 아키텍처·데이터 계약·평가 설계 |

## 빠른 시작 (데모 모드 — GPU·모델 불필요)

```bash
# 1) 백엔드 (데모: 내장 샘플 + 규칙 판단자)
cd backend
pip install -r requirements.txt
REVIEW_MODE=demo uvicorn app:app --host 0.0.0.0 --port 8080

# 2) 프론트엔드 (다른 터미널)
cd frontend
npm install
npm run dev            # → http://localhost:3000/review
```

## 실제 추론 모드 (GPU + 학습된 가중치 필요)

```bash
cd backend
CUDA_VISIBLE_DEVICES=0 OCR_MODE=real JUDGE_LLM=1 REVIEW_MODE=real \
  uvicorn app:app --host 0.0.0.0 --port 8080
```
브라우저에서 서류 사진을 업로드하면 ①→②→③→④가 실행된다.

## 단계별 학습·평가

```bash
# ① 탐지 (AI-Hub 금융 OCR 데이터 필요)
cd yolo_handwriting
python build_dataset.py            # AI-Hub → YOLO 포맷 데이터셋
python train.py                    # YOLO26m 학습 (imgsz 1280)
python eval.py                     # mAP / P / R

# ② OCR
cd ocr
python build_ocr_trainset.py       # 탐지 박스 크롭 → trocr_data/
python train_trocr.py --data trocr_data --epochs 3 --bs 24   # ko-TrOCR 파인튜닝
python eval_cer.py --selftest      # 평가 하네스 자체검증

# ③ 판단자 ablation (텍스트만 vs 텍스트+위치)
cd judge
python ablation.py --eval eval_set.jsonl --judge rule        # 규칙 baseline
python ablation.py --eval eval_set.jsonl --judge qwen_hf      # 경량 LLM (GPU)
```

## 필요 환경

- **Python 3.10+** — `backend/requirements.txt` (ultralytics, transformers, fastapi, uvicorn, torch …)
- **Node 18+** — 프론트엔드 (`frontend/package.json`)
- **GPU** — 학습 및 실제 추론(OCR·LLM)에 필요. 데모 모드는 CPU로 동작.

## 포함되지 않은 것 (용량·라이선스)

코드만 포함한다. 아래는 별도로 준비한다.
- **AI-Hub 「대규모 OCR 데이터(금융·물류)」** 원천/라벨 데이터 (탐지·OCR 학습용)
- 학습된 가중치: `yolo_handwriting/runs/.../best.pt`, `ocr/runs_trocr/best/`
- 모델 캐시(`ddobokki/ko-trocr`, `Qwen/Qwen3.5-9B` 등)는 최초 실행 시 자동 다운로드

## 모듈

- 탐지: Ultralytics **YOLO26m** (imgsz 1280)
- OCR: **ko-TrOCR** (`ddobokki/ko-trocr` 도메인 파인튜닝)
- 판단 LLM: **Qwen3.5-9B** (형식·논리 비정형 오류·안내문 생성)
- 행정구역 KB: 17 시도 → 228 시군구 (`judge/region_db.json`)
- 백엔드 **FastAPI** · 프론트 **Next.js + TypeScript**
