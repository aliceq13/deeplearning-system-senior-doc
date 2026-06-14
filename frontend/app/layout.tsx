import "./globals.css";
import type { Metadata } from "next";
import { Providers } from "@/components/Providers";
import { AccessibilityBar } from "@/components/AccessibilityBar";
import { BankHeader } from "@/components/BankHeader";
import { BankFooter } from "@/components/BankFooter";

export const metadata: Metadata = {
  title: "신한 시니어뱅킹 · 손글씨 서류검사",
  description: "시니어 친화 손글씨 금융 서식 자동 검증 — 신한 스타일 데모",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body className="flex min-h-screen flex-col">
        <Providers>
          <a href="#main" className="skip-link">
            본문 바로가기
          </a>
          <AccessibilityBar />
          <BankHeader />
          <main id="main" className="mx-auto w-full max-w-container flex-1 px-4 py-8">
            {children}
          </main>
          <BankFooter />
        </Providers>
      </body>
    </html>
  );
}
