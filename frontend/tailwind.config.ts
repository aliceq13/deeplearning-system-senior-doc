import type { Config } from "tailwindcss";

// 토큰은 senior-finance-frontend 스킬 §1과 1:1 동기화. 신한은행 스타일 × 시니어 접근성.
// 하드코딩 색 금지 — 여기서만 정의.
const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Shinhan Blue (공식 #0046FF) = 브랜드
        brand: { DEFAULT: "#0046FF", hover: "#0039CC", 500: "#2D6BFF" },
        shinhan: { 50: "#F2F6FF", 100: "#E5EDFF" },
        navy: "#1A1F36",
        ink: "#1A1A1A",
        muted: "#475467",
        border: "#D0D5DD",
        surface: "#FFFFFF",
        surfaceAlt: "#F9FAFB",
        accent: { cyan: "#00B8D9", orange: "#FF6B2C" },
        danger: { DEFAULT: "#C0142C", soft: "#FDECEE" },
        warning: { DEFAULT: "#B25E00", text: "#8A5200", soft: "#FFF4E0" },
        success: { DEFAULT: "#1E7F3D", soft: "#E7F5EC" },
      },
      fontSize: {
        display: ["40px", { lineHeight: "52px", fontWeight: "700" }],
        h1: ["32px", { lineHeight: "42px", fontWeight: "700" }],
        h2: ["24px", { lineHeight: "32px", fontWeight: "700" }],
        h3: ["18px", { lineHeight: "26px", fontWeight: "600" }],
        balance: ["30px", { lineHeight: "38px", fontWeight: "700" }],
      },
      borderRadius: { xl: "12px", card: "16px", btn: "12px", input: "10px", cta: "14px" },
      minHeight: { touch: "48px", btn: "56px" },
      boxShadow: {
        card: "0 1px 3px rgba(16,24,40,0.1)",
        cardlg: "0 4px 16px rgba(16,24,40,0.08)",
      },
      maxWidth: { container: "1200px" },
      fontFamily: {
        sans: [
          '"Pretendard Variable"', "Pretendard", "Apple SD Gothic Neo",
          '"Noto Sans KR"', "system-ui", "sans-serif",
        ],
      },
    },
  },
  plugins: [],
};
export default config;
