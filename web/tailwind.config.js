/** 디자인 토큰 — docs/ui.md 색상·폰트·spacing을 그대로 반영(하드코딩 분리). */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: { DEFAULT: "#2563EB", hover: "#1D4ED8", light: "#EFF6FF", border: "#BFDBFE" },
        navy: { 950: "#071A2F", 900: "#0B2239" },
        app: "#F8FAFC",
        ink: { DEFAULT: "#0F172A", sub: "#475569", muted: "#94A3B8" },
        line: "#E2E8F0",
        ok: "#16A34A", warn: "#F59E0B", danger: "#DC2626", info: "#0EA5E9", purple: "#7C3AED",
      },
      fontFamily: {
        sans: ['Pretendard', 'Inter', 'Noto Sans KR', 'Apple SD Gothic Neo', 'sans-serif'],
      },
      borderRadius: { card: "12px", btn: "8px" },
      boxShadow: {
        card: "0 1px 3px rgba(15,23,42,0.08)",
        cardHover: "0 6px 20px rgba(15,23,42,0.10)",
      },
      maxWidth: { content: "1440px" },
    },
  },
  plugins: [],
};
