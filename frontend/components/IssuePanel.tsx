"use client";
import { ReviewResult, Severity } from "@/lib/types";
import { IssueBadge } from "@/components/IssueBadge";
import { useTTS } from "@/hooks/useTTS";

// 이슈 목록 + "이렇게 고치세요" + 🔊 듣기 + 정상 성공 상태 (스킬 §4 IssuePanel)
const ACCENT: Record<Severity, string> = {
  error: "border-l-danger",
  warning: "border-l-warning",
  success: "border-l-success",
};

export function IssuePanel({
  result,
  selectedFieldId,
  onSelect,
}: {
  result: ReviewResult;
  selectedFieldId: number | null;
  onSelect: (id: number) => void;
}) {
  const { supported, speak } = useTTS();
  const { checked, errors, warnings } = result.summary;
  const clean = errors === 0 && warnings === 0;
  const summaryText = clean
    ? `모두 ${checked}곳을 확인했어요. 잘 작성하셨어요. 문제가 없습니다.`
    : `모두 ${checked}곳을 확인했어요. ${errors > 0 ? `${errors}곳은 꼭 고쳐주세요. ` : ""}${warnings > 0 ? `${warnings}곳은 한번 봐주세요.` : ""}`;

  return (
    <section aria-label="검사 결과" className="flex flex-col gap-4">
      {/* 요약 (aria-live) + 전체 듣기 */}
      <div className="surface-card rounded-card border border-border bg-surface p-6 shadow-card" aria-live="polite">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-2xl font-extrabold text-navy">검사 결과</h2>
            <p className="mt-2 text-xl leading-relaxed">
              모두 <b className="text-navy">{checked}</b>곳을 확인했어요.{" "}
              {errors > 0 && (
                <>
                  <b className="text-danger">{errors}곳</b>은 꼭 고쳐주세요.{" "}
                </>
              )}
              {warnings > 0 && (
                <>
                  <b className="text-warning-text">{warnings}곳</b>은 한번 봐주세요.
                </>
              )}
              {clean && <span className="font-bold text-success">잘 작성하셨어요!</span>}
            </p>
          </div>
          {supported && (
            <button
              onClick={() => speak(summaryText)}
              aria-label="검사 결과 전체를 음성으로 듣기"
              className="inline-flex min-h-touch shrink-0 items-center gap-2 rounded-btn border border-border bg-surface px-4 text-lg font-bold text-navy hover:bg-softblue-50 focus-visible:outline-none"
            >
              🔊 전체 듣기
            </button>
          )}
        </div>
      </div>

      {clean ? (
        /* 정상 — 안심시키는 성공 상태 */
        <div className="surface-card flex items-center gap-4 rounded-card border-2 border-success bg-success-soft p-7">
          <span className="grid h-14 w-14 shrink-0 place-items-center rounded-full bg-success text-3xl font-bold text-white" aria-hidden>
            ✓
          </span>
          <div>
            <p className="text-2xl font-extrabold text-success">모든 칸이 정상입니다</p>
            <p className="mt-1 text-lg text-muted">빠진 칸이나 잘못된 곳이 없어요. 안심하세요.</p>
          </div>
        </div>
      ) : (
        <ul className="flex flex-col gap-3">
          {result.issues.map((iss) => {
            const sel = iss.field_id === selectedFieldId;
            const readText = `${iss.message} ${iss.fix ?? ""}`;
            return (
              <li
                key={iss.field_id}
                className={`surface-card overflow-hidden rounded-card border border-l-4 bg-surface shadow-card ${ACCENT[iss.severity]} ${
                  sel ? "border-brand ring-2 ring-brand" : "border-border"
                }`}
              >
                <button onClick={() => onSelect(iss.field_id)} className="w-full p-5 text-left focus-visible:outline-none">
                  <IssueBadge severity={iss.severity} />
                  <p className="mt-3 text-xl font-bold text-navy">{iss.message}</p>
                  {iss.fix ? <p className="mt-1 text-lg text-muted">고치는 방법: {iss.fix}</p> : null}
                </button>
                {supported && (
                  <div className="border-t border-border px-5 py-3">
                    <button
                      onClick={() => speak(readText)}
                      className="inline-flex min-h-touch items-center gap-2 text-lg font-bold text-brand hover:underline focus-visible:outline-none"
                    >
                      🔊 음성으로 듣기
                    </button>
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
