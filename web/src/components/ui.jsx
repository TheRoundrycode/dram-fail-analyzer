// 공통 UI 프리미티브 — Card / KPI / Section / Badge / DataTable / Delta.
import CountUp from "react-countup";
import { motion } from "framer-motion";

export function Card({ children, className = "", hover = false }) {
  return <div className={`card ${hover ? "card-hover" : ""} ${className}`}>{children}</div>;
}

export function Section({ title, right, children }) {
  return (
    <section className="mb-6">
      {title && (
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-[18px] font-bold text-ink">{title}</h2>
          {right}
        </div>
      )}
      {children}
    </section>
  );
}

const TONE = {
  ok: "text-ok bg-emerald-50", warn: "text-warn bg-amber-50",
  danger: "text-danger bg-red-50", info: "text-info bg-sky-50",
  muted: "text-ink-muted bg-slate-100", brand: "text-brand bg-brand-light",
};
export function Badge({ tone = "muted", children }) {
  return <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[12px] font-semibold ${TONE[tone]}`}>{children}</span>;
}

export function Delta({ value, suffix = "" }) {
  if (value == null) return null;
  const up = value >= 0;
  return (
    <span className={`text-[12px] font-semibold ${up ? "text-ok" : "text-danger"}`}>
      {up ? "▲" : "▼"} {Math.abs(value)}{suffix}
    </span>
  );
}

// KPI 카드 — 숫자는 count-up 애니메이션(0.8~1.4s, easing).
export function KPI({ label, value, decimals = 0, prefix = "", suffix = "", delta, tone = "ink", icon: Icon, idx = 0 }) {
  return (
    <motion.div className="card card-hover"
      initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: idx * 0.06 }}>
      <div className="flex items-center justify-between mb-2">
        <span className="text-[14px] font-semibold text-ink-sub">{label}</span>
        {Icon && <span className="text-brand bg-brand-light p-1.5 rounded-lg"><Icon size={16} /></span>}
      </div>
      <div className={`text-[28px] font-bold leading-tight ${tone === "danger" ? "text-danger" : "text-ink"}`}>
        <CountUp end={Number(value) || 0} duration={1.1} decimals={decimals} separator=","
          prefix={prefix} suffix={suffix} useEasing />
      </div>
      {delta != null && <div className="mt-1"><Delta value={delta} suffix={suffix.includes("%") ? "%p" : ""} /> <span className="text-[12px] text-ink-muted">전일 대비</span></div>}
    </motion.div>
  );
}

// 범용 테이블 — columns: [{key,label,render?,align?}]
export function DataTable({ columns, rows, rowKey }) {
  return (
    <div className="overflow-x-auto rounded-card border border-line">
      <table className="w-full border-collapse">
        <thead>
          <tr>{columns.map((c) => <th key={c.key} className={`th ${c.align === "right" ? "text-right" : ""}`}>{c.label}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={rowKey ? r[rowKey] : i} className="hover:bg-app transition-colors">
              {columns.map((c) => (
                <td key={c.key} className={`td ${c.align === "right" ? "text-right tabular-nums" : ""}`}>
                  {c.render ? c.render(r) : r[c.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Page({ children }) {
  return (
    <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35 }}>
      {children}
    </motion.div>
  );
}
