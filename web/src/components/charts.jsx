// Recharts 래퍼 — 색상 토큰 통일 + 기본 등장/전환 애니메이션.
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ReferenceLine, BarChart, Bar, Cell, PieChart, Pie,
} from "recharts";

const C = { brand: "#2563EB", brand2: "#60A5FA", base: "#94A3B8", abnormal: "#EF4444",
  normal: "#3B82F6", ok: "#22C55E", warn: "#F59E0B", grid: "#E2E8F0" };
const PIE = [C.brand, C.brand2, C.warn, C.abnormal, "#A78BFA", "#34D399"];
const box = { fontSize: 12, borderRadius: 10, border: "1px solid #E2E8F0" };

export function TrendLine({ data, baseline }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <LineChart data={data} margin={{ top: 10, right: 16, left: -8, bottom: 0 }}>
        <CartesianGrid stroke={C.grid} vertical={false} />
        <XAxis dataKey="test_date" tickLine={false} axisLine={{ stroke: C.grid }} />
        <YAxis tickLine={false} axisLine={false} unit="%" />
        <Tooltip contentStyle={box} formatter={(v) => [v + "%", "불량률"]} />
        {baseline != null && <ReferenceLine y={baseline} stroke={C.base} strokeDasharray="4 4" />}
        <Line type="monotone" dataKey="fail_rate" stroke={C.brand} strokeWidth={2.5}
          dot={{ r: 3, fill: C.brand }} activeDot={{ r: 5 }} animationDuration={900} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function SpcChart({ data }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <LineChart data={data} margin={{ top: 10, right: 16, left: -8, bottom: 0 }}>
        <CartesianGrid stroke={C.grid} vertical={false} />
        <XAxis dataKey="test_date" tickLine={false} axisLine={{ stroke: C.grid }} />
        <YAxis tickLine={false} axisLine={false} unit="%" />
        <Tooltip contentStyle={box} />
        <Line type="monotone" dataKey="ucl" stroke={C.abnormal} strokeDasharray="4 4" strokeWidth={1} dot={false} name="UCL" isAnimationActive={false} />
        <Line type="monotone" dataKey="lcl" stroke={C.abnormal} strokeDasharray="4 4" strokeWidth={1} dot={false} name="LCL" isAnimationActive={false} />
        <Line type="monotone" dataKey="center" stroke={C.base} strokeDasharray="2 2" strokeWidth={1} dot={false} name="중심선" isAnimationActive={false} />
        <Line type="monotone" dataKey="fail_rate" stroke={C.brand} strokeWidth={2.5}
          name="불량률" dot={(p) => <circle cx={p.cx} cy={p.cy} r={p.payload.out ? 6 : 3} fill={p.payload.out ? C.abnormal : C.brand} />}
          animationDuration={900} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function FailDonut({ data }) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <PieChart>
        <Pie data={data} dataKey="count" nameKey="code" innerRadius={62} outerRadius={92}
          paddingAngle={2} animationDuration={900}>
          {data.map((_, i) => <Cell key={i} fill={PIE[i % PIE.length]} />)}
        </Pie>
        <Tooltip contentStyle={box} />
      </PieChart>
    </ResponsiveContainer>
  );
}

export function VarBar({ data, baseline }) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data} margin={{ top: 10, right: 16, left: -8, bottom: 0 }}>
        <CartesianGrid stroke={C.grid} vertical={false} />
        <XAxis dataKey="group" tickLine={false} axisLine={{ stroke: C.grid }} interval={0} angle={-25} textAnchor="end" height={56} />
        <YAxis tickLine={false} axisLine={false} unit="%" />
        <Tooltip contentStyle={box} formatter={(v) => [v + "%", "불량률"]} />
        {baseline != null && <ReferenceLine y={baseline} stroke={C.base} strokeDasharray="4 4" />}
        <Bar dataKey="fail_rate" radius={[4, 4, 0, 0]} animationDuration={800}>
          {data.map((d, i) => <Cell key={i} fill={baseline != null && d.fail_rate > baseline ? C.abnormal : C.normal} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export function CostBars({ data }) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data} margin={{ top: 10, right: 16, left: 8, bottom: 0 }}>
        <CartesianGrid stroke={C.grid} vertical={false} />
        <XAxis dataKey="label" tickLine={false} axisLine={{ stroke: C.grid }} interval={0} angle={-20} textAnchor="end" height={56} />
        <YAxis tickLine={false} axisLine={false} tickFormatter={(v) => (v / 1e6).toFixed(0) + "M"} />
        <Tooltip contentStyle={box} formatter={(v) => [Number(v).toLocaleString("ko-KR") + "원", ""]} />
        <Bar dataKey="value" radius={[4, 4, 0, 0]} animationDuration={800}>
          {data.map((d, i) => <Cell key={i} fill={d.value < 0 ? C.abnormal : d.kind === "total" ? C.ok : C.normal} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
