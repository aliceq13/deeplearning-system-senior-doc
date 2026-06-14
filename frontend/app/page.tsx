import Link from "next/link";
import { ServiceCard } from "@/components/ServiceCard";

export default function Home() {
  return (
    <div className="space-y-14">
      {/* 히어로 */}
      <section className="overflow-hidden rounded-card bg-softblue-50">
        <div className="grid items-center gap-8 px-6 py-12 md:grid-cols-2 md:px-12 md:py-16">
          <div>
            <span className="inline-flex items-center gap-2 rounded-full bg-brand/10 px-4 py-1.5 text-base font-bold text-brand">
              AI 손글씨 서류 검사
            </span>
            <h1 className="mt-4 text-display font-extrabold leading-tight text-navy">
              손으로 적은 서류,
              <br />
              <span className="text-brand">빠진 곳·틀린 곳</span>을<br />
              찾아드려요
            </h1>
            <p className="mt-5 max-w-md text-xl leading-relaxed text-muted">
              서류를 사진으로 올리면 AI가 손글씨를 읽고, 빠진 칸이나 잘못 적은 곳을 표시해 드립니다.
              글씨를 크게 키우거나 음성으로 들으실 수 있어요.
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link
                href="/review"
                className="inline-flex min-h-btn items-center justify-center rounded-cta bg-brand px-8 text-xl font-bold text-white hover:bg-brand-hover focus-visible:outline-none"
              >
                서류 검사 시작하기
              </Link>
              <Link
                href="/review"
                className="inline-flex min-h-btn items-center justify-center rounded-cta border-2 border-brand bg-surface px-8 text-xl font-bold text-brand hover:bg-softblue-100 focus-visible:outline-none"
              >
                예시 먼저 보기
              </Link>
            </div>
          </div>
          {/* 우측 비주얼 카드 */}
          <div className="relative">
            <div className="surface-card mx-auto max-w-sm rounded-card border border-border bg-surface p-6 shadow-cardlg">
              <div className="flex items-center justify-between">
                <span className="text-lg font-bold text-navy">검사 결과</span>
                <span className="rounded-full bg-success-soft px-3 py-1 text-base font-bold text-success">
                  검사 완료
                </span>
              </div>
              <div className="mt-4 space-y-3">
                <div className="flex items-center gap-3 rounded-xl bg-danger-soft px-4 py-3">
                  <span className="text-xl" aria-hidden>🔴</span>
                  <div>
                    <div className="font-bold text-danger">필요한 칸이 비어 있어요</div>
                    <div className="text-base text-muted">전화번호 칸</div>
                  </div>
                </div>
                <div className="flex items-center gap-3 rounded-xl bg-warning-soft px-4 py-3">
                  <span className="text-xl" aria-hidden>🟡</span>
                  <div>
                    <div className="font-bold text-warning-text">숫자 형식을 확인하세요</div>
                    <div className="text-base text-muted">계좌번호 칸</div>
                  </div>
                </div>
                <div className="flex items-center gap-3 rounded-xl bg-success-soft px-4 py-3">
                  <span className="text-xl" aria-hidden>🟢</span>
                  <div className="font-bold text-success">나머지 30칸은 정상이에요</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 서비스 카드 */}
      <section>
        <h2 className="text-h2 font-extrabold text-navy">무엇을 도와드릴까요?</h2>
        <div className="mt-6 grid gap-5 md:grid-cols-2 lg:grid-cols-4">
          <ServiceCard
            icon="📄"
            title="손글씨 서류검사"
            desc="사진 한 장이면 빠진 칸·틀린 곳을 찾아드려요."
            href="/review"
            highlight
          />
          <ServiceCard icon="💳" title="계좌·잔액 조회" desc="내 계좌와 거래내역을 한눈에 봅니다." />
          <ServiceCard icon="💸" title="간편 이체" desc="큰 글씨로 쉽고 안전하게 보냅니다." />
          <ServiceCard icon="🎧" title="원격 도움" desc="어려우면 직원이 화면으로 도와드려요." />
        </div>
      </section>

      {/* 신뢰 / 안내 띠 */}
      <section className="rounded-card border border-border bg-surface p-6 shadow-card md:p-8">
        <div className="grid gap-6 text-center md:grid-cols-3">
          {[
            ["크게·또렷하게", "큰 글씨, 높은 대비, 음성 안내로 누구나 쉽게"],
            ["색·아이콘·글로 안내", "수정 필요(🔴)·검토 필요(🟡)·정상(🟢)을 한눈에"],
            ["3단계면 끝", "사진 올리기 → AI 검사 → 결과 확인"],
          ].map(([t, d]) => (
            <div key={t}>
              <div className="text-xl font-bold text-navy">{t}</div>
              <p className="mt-1 text-lg text-muted">{d}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
