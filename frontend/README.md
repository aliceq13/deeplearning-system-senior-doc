# 시니어 친화 손글씨 금융 서류 도우미 — 프론트엔드

10조 프로젝트의 **시니어 UX 프론트엔드**. 디자인 시스템(토큰·컴포넌트·접근성 규칙)은 스킬
`senior-finance-frontend`(SSOT)를 따른다. 전체 시스템 설계는 `../DESIGN.md` 참고.

## 실행
```bash
cd frontend
npm install
npm run dev      # http://localhost:3000
```
- `/`        시작 화면
- `/review`  **문서 검증 뷰**(스캔 이미지 + 손글씨 박스 오버레이 + 이슈/교정 + TTS) — 현재 mock 데이터

## 구조
```
app/            라우트(layout, page=시작, review/page=검증뷰) + globals.css(토큰)
components/     UI(Button, FormViewer, IssuePanel, IssueBadge, AccessibilityBar, StepIndicator)
                Providers(접근성 컨텍스트)
hooks/useTTS    Web Speech ko-KR 음성안내
lib/types       백엔드 계약 타입(DESIGN.md §3)
lib/mockData    데모용 검사결과(실 데이터로 교체 예정)
public/sample-form.png  데모 이미지
tailwind.config.ts + app/globals.css  ← 디자인 토큰(스킬 §1과 동기화)
```

## 접근성(스킬 §2)
- 본문 ≥18px, 글씨 크게(22px)/고대비 토글, 터치 ≥48px, 포커스 가시
- 색만으로 의미 전달 금지(색+아이콘+텍스트), `aria-live` 결과 알림, 키보드 사용 가능
- 음성 안내(TTS)

## 백엔드 연동(다음)
`lib/mockData.ts` → 백엔드 `/api/review`(FastAPI 오케스트레이터) 응답으로 교체.
응답 스키마는 `lib/types.ts`(=`ReviewResult`)와 동일.
