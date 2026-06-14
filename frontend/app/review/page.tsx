"use client";
import { useState, type ChangeEvent } from "react";
import { ReviewResult } from "@/lib/types";
import { fetchReview, uploadReview } from "@/lib/api";
import { FormViewer } from "@/components/FormViewer";
import { IssuePanel } from "@/components/IssuePanel";
import { StepIndicator } from "@/components/StepIndicator";

export default function ReviewPage() {
  const [result, setResult] = useState<ReviewResult | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onFile(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    setLoading(true);
    setError(null);
    setSelected(null);
    try {
      setResult(await uploadReview(file));
    } catch {
      setError("분석에 실패했어요. 잠시 후 다시 시도해 주세요.");
    } finally {
      setLoading(false);
    }
  }

  async function loadSample() {
    setLoading(true);
    setError(null);
    setSelected(null);
    try {
      setResult(await fetchReview());
    } finally {
      setLoading(false);
    }
  }

  const UploadBtn = ({ label }: { label: string }) => (
    <label className="inline-flex min-h-btn cursor-pointer items-center justify-center rounded-cta bg-brand px-8 text-xl font-bold text-white hover:bg-brand-hover focus-within:outline-none">
      📷 {label}
      <input type="file" accept="image/*" className="hidden" onChange={onFile} />
    </label>
  );

  return (
    <div>
      <StepIndicator current={2} total={3} />
      <h1 className="mb-2 text-h1 font-extrabold text-navy">서류 사진을 올려 주세요</h1>
      <p className="mb-8 text-xl text-muted">
        사진을 올리면 AI가 손글씨를 읽고, 빠진 칸·잘못 적은 곳을 찾아 드려요.
      </p>

      {/* 빈 상태: 큰 드롭존 카드 */}
      {!result && !loading && !error && (
        <div className="surface-card rounded-card border-2 border-dashed border-brand/40 bg-softblue-50 p-10 text-center md:p-16">
          <div className="mx-auto grid h-20 w-20 place-items-center rounded-2xl bg-surface text-4xl shadow-card" aria-hidden>
            📄
          </div>
          <p className="mt-5 text-2xl font-bold text-navy">서류 사진을 올려 주세요</p>
          <p className="mt-2 text-lg text-muted">은행·보험·증권 신고서 등 손으로 작성한 서류 사진이면 됩니다.</p>
          <div className="mt-7 flex flex-wrap justify-center gap-3">
            <UploadBtn label="서류 사진 올리기" />
            <button
              onClick={loadSample}
              className="inline-flex min-h-btn items-center justify-center rounded-cta border-2 border-brand bg-surface px-8 text-xl font-bold text-brand hover:bg-softblue-100 focus-visible:outline-none"
            >
              샘플로 보기
            </button>
          </div>
          <p className="mt-6 text-base text-muted">AI가 약 10초 안에 검사해 드려요 · 사진은 저장되지 않습니다</p>
        </div>
      )}

      {/* 처리 중 */}
      {loading && (
        <div className="rounded-card border border-border bg-surface p-12 text-center shadow-card">
          <div className="mx-auto mb-4 h-12 w-12 animate-spin rounded-full border-4 border-softblue-100 border-t-brand" aria-hidden />
          <p className="text-2xl font-bold text-navy">AI가 분석하고 있어요…</p>
          <p className="mt-2 text-lg text-muted">손글씨 탐지 → 글자 인식 → 빠진 칸·오류 검사</p>
        </div>
      )}

      {/* 오류 */}
      {error && !loading && (
        <div className="rounded-card border-2 border-danger bg-danger-soft p-6">
          <p className="text-xl font-bold text-danger">{error}</p>
          <div className="mt-4 flex gap-3">
            <UploadBtn label="다시 올리기" />
            <button onClick={loadSample} className="rounded-cta border-2 border-border bg-surface px-6 text-lg font-bold text-navy hover:bg-surfaceAlt">
              샘플로 보기
            </button>
          </div>
        </div>
      )}

      {/* 결과 */}
      {result && !loading && (
        <>
          <div className="mb-5 flex flex-wrap items-center gap-x-6 gap-y-2 rounded-card border border-border bg-surface px-6 py-4 text-xl shadow-card">
            <span>
              검사한 칸 <b className="tnum text-navy">{result.summary.checked}</b>개
            </span>
            <span className="text-danger">
              🔴 수정 필요 <b className="tnum">{result.summary.errors}</b>곳
            </span>
            <span className="text-warning-text">
              🟡 검토 필요 <b className="tnum">{result.summary.warnings}</b>곳
            </span>
            <div className="ml-auto flex gap-2">
              <UploadBtn label="다른 서류" />
            </div>
          </div>
          <p className="mb-4 text-lg text-muted">표시된 곳을 누르면 어떻게 고쳐야 하는지 알려드려요.</p>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <FormViewer result={result} selectedFieldId={selected} onSelect={setSelected} showAllRegions />
            <IssuePanel result={result} selectedFieldId={selected} onSelect={setSelected} />
          </div>
        </>
      )}
    </div>
  );
}
