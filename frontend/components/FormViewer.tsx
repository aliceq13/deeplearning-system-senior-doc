"use client";
import { ReviewResult, Severity } from "@/lib/types";

const BORDER: Record<Severity, string> = {
  error: "border-danger",
  warning: "border-warning",
  success: "border-success",
};
const FILL: Record<Severity, string> = {
  error: "bg-danger/10",
  warning: "bg-warning/10",
  success: "bg-success/10",
};

// 스캔 이미지 + 정규화 bbox 오버레이. 클릭 시 해당 이슈 선택. (스킬 §4 FormViewer)
export function FormViewer({
  result,
  selectedFieldId,
  onSelect,
  showAllRegions = false,
}: {
  result: ReviewResult;
  selectedFieldId: number | null;
  onSelect: (id: number) => void;
  showAllRegions?: boolean;
}) {
  const { width, height } = result;
  const pct = (b: number[], i: 0 | 1) => ({
    left: `${(b[0] / width) * 100}%`,
    top: `${(b[1] / height) * 100}%`,
    width: `${((b[2] - b[0]) / width) * 100}%`,
    height: `${((b[3] - b[1]) / height) * 100}%`,
  });

  return (
    <div className="surface-card overflow-hidden rounded-xl border-2 border-border bg-surface">
      <div className="relative">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={result.image_url} alt="검사한 금융 서식 이미지" className="block w-full" />

        {/* 탐지된 손글씨 전체(옅게) */}
        {showAllRegions &&
          result.fields.map((f) => (
            <div
              key={`r-${f.id}`}
              className="absolute rounded-sm border border-brand/50"
              style={pct(f.bbox, 0)}
              aria-hidden
            />
          ))}

        {/* 이슈 박스(강조, 클릭 가능) */}
        {result.issues.map((iss) => {
          const sel = iss.field_id === selectedFieldId;
          return (
            <button
              key={`i-${iss.field_id}`}
              onClick={() => onSelect(iss.field_id)}
              aria-label={`${iss.severity === "error" ? "수정 필요" : "검토 필요"}: ${iss.message}`}
              className={`absolute rounded-sm border-4 ${BORDER[iss.severity]} ${FILL[iss.severity]} ${
                sel ? "ring-4 ring-brand" : ""
              } focus-visible:outline-none`}
              style={pct(iss.bbox, 0)}
            />
          );
        })}
      </div>
    </div>
  );
}
