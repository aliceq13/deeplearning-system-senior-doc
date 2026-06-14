const STEPS = ["사진 올리기", "AI 검사", "결과 확인"];

export function StepIndicator({ current, total }: { current: number; total: number }) {
  const pct = Math.round((current / total) * 100);
  return (
    <div className="mb-7">
      <div className="flex items-center justify-between">
        <p className="text-lg font-bold text-navy">
          <span className="text-brand">{current}</span> / {total} 단계 · {STEPS[current - 1] ?? ""}
        </p>
      </div>
      <div className="mt-2 h-2.5 w-full overflow-hidden rounded-full bg-surfaceAlt" aria-hidden>
        <div
          className="h-full rounded-full bg-gradient-to-r from-brand to-[#6A5CFF] transition-[width] duration-500"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
