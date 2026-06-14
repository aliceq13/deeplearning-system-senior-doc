// 은행 푸터 (스킬 §1.5). navy 배경, 다단 링크 + 고객센터 + 면책 고지.
const COLS: [string, string[]][] = [
  ["서비스", ["손글씨 서류검사", "개인뱅킹", "금융상품 안내"]],
  ["고객지원", ["자주 묻는 질문", "원격 도움 받기", "가까운 영업점"]],
  ["약관·정책", ["이용약관", "개인정보처리방침", "신용정보활용동의"]],
];

export function BankFooter() {
  return (
    <footer className="mt-20 bg-navy text-white">
      <div className="mx-auto max-w-container px-4 py-12">
        <div className="grid gap-8 md:grid-cols-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="grid h-8 w-8 place-items-center rounded-lg bg-brand text-base font-extrabold text-white">
                신
              </span>
              <span className="text-lg font-extrabold">신한 시니어뱅킹</span>
            </div>
            <p className="mt-3 text-base leading-relaxed text-white/70">
              손글씨로 적은 금융 서류를
              <br />
              쉽고 정확하게 도와드립니다.
            </p>
          </div>
          {COLS.map(([title, items]) => (
            <nav key={title} aria-label={title}>
              <div className="font-bold">{title}</div>
              <ul className="mt-3 space-y-2 text-base text-white/70">
                {items.map((i) => (
                  <li key={i}>
                    <a href="/" className="hover:text-white">
                      {i}
                    </a>
                  </li>
                ))}
              </ul>
            </nav>
          ))}
        </div>
        <div className="mt-10 flex flex-col gap-3 border-t border-white/15 pt-6 text-sm text-white/60 md:flex-row md:items-center md:justify-between">
          <div>
            고객센터 <b className="tnum text-lg text-white">1599-0000</b>{" "}
            <span className="text-white/50">평일 09:00~18:00</span>
          </div>
          <div>딥러닝시스템 10조 · 본 화면은 학습용 데모이며 실제 신한은행과 무관합니다.</div>
        </div>
      </div>
    </footer>
  );
}
