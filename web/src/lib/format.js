export const won = (n) => (n == null ? "-" : Number(n).toLocaleString("ko-KR") + "원");
export const num = (n) => (n == null ? "-" : Number(n).toLocaleString("ko-KR"));
export const pct = (n) => (n == null ? "-" : n + "%");

// 확신도/신호 라벨 → 상태 색상 토큰
export const confColor = (c) =>
  ({ 높음: "ok", 중간: "warn", 낮음: "muted" }[c] || "muted");
