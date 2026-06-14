import Link from "next/link";

// 은행 GNB (스킬 §1.5). 신한 스타일 헤더 — 워드마크 + 메뉴 + 로그인/CTA. sticky.
const MENU = [
  { label: "개인뱅킹", href: "/" },
  { label: "금융상품", href: "/" },
  { label: "손글씨 서류검사", href: "/review" },
  { label: "고객지원", href: "/" },
];

export function BankHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-border bg-surface">
      <div className="mx-auto flex h-16 max-w-container items-center gap-6 px-4">
        <Link href="/" className="flex shrink-0 items-center gap-2" aria-label="신한 시니어뱅킹 홈">
          <span className="grid h-9 w-9 place-items-center rounded-lg bg-brand text-lg font-extrabold text-white">
            신
          </span>
          <span className="text-xl font-extrabold text-navy">
            신한 <span className="text-brand">시니어뱅킹</span>
          </span>
        </Link>
        <nav className="hidden items-center gap-1 lg:flex" aria-label="주 메뉴">
          {MENU.map((m) => (
            <Link
              key={m.label}
              href={m.href}
              className="rounded-lg px-4 py-2 text-lg font-semibold text-navy hover:bg-shinhan-50 focus-visible:outline-none"
            >
              {m.label}
            </Link>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-3">
          <Link href="/" className="hidden text-lg font-semibold text-muted hover:text-navy sm:block">
            로그인
          </Link>
          <Link
            href="/review"
            className="inline-flex min-h-touch items-center justify-center rounded-btn bg-brand px-5 text-lg font-bold text-white hover:bg-brand-hover focus-visible:outline-none"
          >
            서류 검사
          </Link>
        </div>
      </div>
    </header>
  );
}
