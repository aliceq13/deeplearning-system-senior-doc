import { Severity } from "@/lib/types";

// 색만으로 의미 전달 금지 → 색+아이콘+텍스트 (스킬 §2)
const MAP: Record<Severity, { icon: string; label: string; cls: string }> = {
  error: { icon: "🔴", label: "수정 필요", cls: "text-danger bg-danger-soft" },
  warning: { icon: "🟡", label: "검토 필요", cls: "text-warning-text bg-warning-soft" },
  success: { icon: "🟢", label: "정상", cls: "text-success bg-success-soft" },
};

export function IssueBadge({ severity }: { severity: Severity }) {
  const m = MAP[severity];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1 text-lg font-bold ${m.cls}`}
    >
      <span aria-hidden>{m.icon}</span>
      {m.label}
    </span>
  );
}
