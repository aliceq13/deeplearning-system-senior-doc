import Link from "next/link";

// 서비스 카드 (스킬 §1.5 / §4). 아이콘 + 제목 + 설명 + 화살표. radius16, shadow-card.
export function ServiceCard({
  icon,
  title,
  desc,
  href = "/",
  highlight = false,
}: {
  icon: string;
  title: string;
  desc: string;
  href?: string;
  highlight?: boolean;
}) {
  return (
    <Link
      href={href}
      className={`surface-card group flex flex-col rounded-card border p-6 shadow-card transition-shadow hover:shadow-cardlg focus-visible:outline-none ${
        highlight ? "border-brand bg-softblue-50" : "border-border bg-surface"
      }`}
    >
      <div
        className={`grid h-12 w-12 place-items-center rounded-xl text-2xl ${
          highlight ? "bg-brand text-white" : "bg-softblue-100 text-brand"
        }`}
        aria-hidden
      >
        {icon}
      </div>
      <h3 className="mt-4 text-h3 font-bold text-navy">{title}</h3>
      <p className="mt-1 flex-1 text-base text-muted">{desc}</p>
      <span className="mt-4 inline-flex items-center gap-1 text-lg font-semibold text-brand">
        바로가기 <span aria-hidden className="transition-transform group-hover:translate-x-1">→</span>
      </span>
    </Link>
  );
}
