# 시니어 친화 손글씨 금융 서류 자동화 시스템 — 설계 문서 (10조)

> 본 문서는 전체 시스템의 아키텍처·인터페이스·평가·구현 로드맵을 정의한다.
> stage1(YOLO) 운영 세부는 런북 스킬 `yolo-handwriting-finance` 참조.

## 1. 목표
고령층이 작성한 **손글씨 금융 서식**을 자동 인식·검증·디지털화한다. 단순 OCR을 넘어 **위치(YOLO)+내용(OCR)을 결합한 경량 LLM 판단자**로 오류·누락을 사전 검출하고, 시니어 친화 UI로 교정을 돕는다.

## 2. 아키텍처 (5단계 파이프라인)
```
[스캔 이미지]
  └─① YOLO26  → 손글씨 영역 박스            (위치)
  └─② DeepSeek-OCR → 영역/문서 텍스트         (내용)        ──┐ YOLO 박스와 IoU 매칭
  └─③ Qwen3-8B 판단자 → 오류/누락 이슈          (판단)  ◀──────┘ "위치+내용" 결합 입력
  └─④ 시니어 피드백 UI → 노랑/빨강 하이라이트 + 18pt 존칭 + TTS
```
설계 원칙: 단계마다 **명확한 JSON 계약**으로 분리 → 독립 교체·독립 평가. 위치·내용이 선분리되므로 판단자는 텍스트 LLM으로 충분.

## 3. 단계 간 데이터 계약
```jsonc
// ① YOLO output
{"image_id":"...", "width":2480,"height":3508,
 "regions":[{"id":0,"bbox":[x1,y1,x2,y2],"conf":0.91}]}

// ② OCR output (YOLO 박스와 매칭)
{"fields":[{"id":0,"bbox":[x1,y1,x2,y2],"text":"부산광역시",
            "data_type":0,"ocr_conf":0.88}]}

// ③ 판단자 output
{"issues":[{"field_id":0,"type":"region_conflict|missing_required|format_error",
            "severity":"error|warning","message":"...","fix":"...","bbox":[...]}],
 "summary":{"checked":17,"errors":1,"warnings":2}}
```

## 4. 평가 설계 (데이터셋이 곧 정답)
AI-Hub 금융 데이터는 bbox별 정답 텍스트·위치를 모두 제공 → 단계별 정량 평가가 깔끔하다.

| 단계 | 지표 | 정답 출처 |
|---|---|---|
| ① YOLO | mAP@0.5, mAP@0.5:0.95, P, R | polygon bbox |
| ② OCR | CER, F1@IoU0.8 | bbox별 `data` 텍스트 |
| ③ 판단자 | 오류검출 Precision/Recall | 오류 주입 평가셋(직접 구축) |

**③ 핵심 Ablation** — 정상 서류에 오류를 주입한 평가셋으로 LLM 입력을 비교:
- (a) **OCR 텍스트만**  vs  (b) **OCR + YOLO 위치**
- 오류 주입 유형: ① 행정구역 모순(예 '부산광역시 서산시') ② 필수항목 빈칸(위치 정보가 핵심) ③ 형식·체크섬 위반(주민번호/계좌 형식)
- 가설: 위치 정보가 특히 "빈칸 누락" 검출 recall을 끌어올린다.

## 5. 기술 스택 / 서빙
| 구성 | 선택 | 비고 |
|---|---|---|
| ① 탐지 | Ultralytics **YOLO26m**, imgsz1280 | 학습 중 |
| ② OCR | **DeepSeek-OCR** (vLLM/transformers) | bbox 텍스트로 CER 평가 |
| ③ 판단 | **Qwen3-8B** (vLLM, JSON 구조화 출력) | 오류 스키마 강제 |
| 백엔드 | **FastAPI** 오케스트레이터 | 이미지→①②③ 실행, 결과 JSON |
| 프론트 | **Next.js+TS+Tailwind**, KRDS 토큰 | `frontend/` |
| TTS | Web Speech API(ko-KR) → 추후 Clova/Google | 시니어 음성안내 |
| 저장 | SQLite(세션) + 파일(이미지/결과) | 데모 규모 |
| GPU | A6000(**공유** — 빈 GPU만 사용) | nvidia-smi로 확인 |

## 6. 리포지토리 구조(목표)
```
deeplearning_system/
  DESIGN.md                  # 본 문서
  yolo_handwriting/          # ① 탐지 (완료/진행)
    build_dataset.py train.py eval.py infer_viz.py verify_labels.py
  ocr/                       # ② OCR + 매칭 + CER 평가
  judge/                     # ③ 판단자 + 오류주입 평가셋 + Ablation
  backend/                   # FastAPI 오케스트레이터(파이프라인 API)
  frontend/                  # 시니어 UX (Next.js)
  data_contracts/            # 단계 간 JSON 스키마(공유)
```

## 7. 구현 현황 (2026-06-10)
1. **stage1 YOLO** — 🟢 학습 중(best mAP50-95 ~0.962). 코드 `yolo_handwriting/`.
2. **stage2 OCR** — 🟡 평가 하네스(CER·IoU 매칭) + DeepSeek-OCR 러너 작성·검증완료(`ocr/`, `--mock`로 실데이터 plumbing 확인). **모델추론만 GPU 대기**.
3. **stage3 판단자** — 🟡 오류주입 평가셋 + 규칙 baseline + **Ablation 실행완료**(`judge/`). Qwen3-8B 스캐폴드 작성(GPU 대기).
   - Ablation 결과(rule): 텍스트만 R=0.666(missing 0.000) → 텍스트+위치 R=1.000(missing 1.000). **위치정보 가치 정량입증.**
4. **backend** — 🟡 FastAPI 오케스트레이터(`backend/`). demo 모드(GT+규칙판단자) 동작·검증, real 모드(GPU) 인터페이스 준비.
5. **frontend** — 🟡 Next.js 골격(`frontend/`) 빌드성공 + 백엔드 연동(mock fallback).
6. **E2E 데모** — ⬜ 페르소나(김순자 72세) 통합(다음).

> 단계별 **비교표·실험 계획**은 `EXPERIMENTS.md`(T1~T14, 후보 모델 조사 포함).
> GPU 확보 후 할 일: DeepSeek-OCR 실측 CER, Qwen3-8B Ablation, pipeline.real_review 연결.

## 8. 프론트/UX 원칙 (요약)
- 본문 ≥18px·사용자 확대, 대비 ≥4.5:1(본문 7:1 지향), 터치 ≥48px
- 드롭다운/슬라이더 지양 → 큰 라디오·버튼, **한 화면 한 작업**(GOV.UK)
- 오류는 **색+아이콘+텍스트**(색만 의존 금지), 노랑=검토/빨강=수정/초록=정상
- 쉬운 말+존칭, TTS 읽어주기, 고대비·큰글씨 모드
- **레퍼런스**: KRDS(krds.go.kr), KWCAG 2.2, GOV.UK Design System, USWDS, W3C WAI Older Users, NN/g 시니어 가이드, Mobbin(실제 뱅킹앱), Toss tech

## 9. 위험/주의
- 입력 해상도 大 → 소형 손글씨 recall 저하 시 imgsz↑ 또는 타일링(SAHI)
- OCR↔YOLO 매칭 정책(IoU 임계, 다대일) 명확화 필요
- 판단자 환각 → JSON 스키마 강제 + 규칙(체크섬)과 LLM 역할 분담
- 공유 GPU 자원 — 빈 GPU 확인 후 사용
