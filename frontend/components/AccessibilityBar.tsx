"use client";
import { useA11y } from "@/components/Providers";

// 헤더 위 얇은 유틸리티 바: 글씨 크게 / 고대비 (스킬 §1, §2). 시니어 접근성 = 프로젝트 USP.
export function AccessibilityBar() {
  const { fontScale, contrast, toggleFontScale, toggleContrast } = useA11y();
  return (
    <div className="w-full border-b border-border bg-surfaceAlt">
      <div className="mx-auto flex max-w-container items-center gap-2 px-4 py-1.5">
        <span className="mr-auto text-base font-semibold text-muted">화면 설정</span>
        <button
          onClick={toggleFontScale}
          aria-pressed={fontScale === "large"}
          className="min-h-touch rounded-lg border border-border bg-surface px-3 text-base font-bold text-navy hover:bg-softblue-50 focus-visible:outline-none"
        >
          {fontScale === "large" ? "가 글씨 보통" : "가 글씨 크게"}
        </button>
        <button
          onClick={toggleContrast}
          aria-pressed={contrast === "high"}
          className="min-h-touch rounded-lg border border-border bg-surface px-3 text-base font-bold text-navy hover:bg-softblue-50 focus-visible:outline-none"
        >
          {contrast === "high" ? "고대비 끄기" : "고대비"}
        </button>
      </div>
    </div>
  );
}
