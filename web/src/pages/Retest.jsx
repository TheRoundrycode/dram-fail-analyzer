// 강화 A2) Retest 전환 매트릭스 — Fail→Pass / Fail→Fail 을 차원별로(재현성 신호, 원인 확정 아님).
import { useState } from "react";
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, DataTable, Page, Badge } from "../components/ui.jsx";

const TONE = (c) =>
  c.includes("접촉") ? "warn" : c.includes("제품") ? "info" : c.includes("표본") ? "muted" : "purple";

export default function Retest() {
  const { data, loading, error } = useData();
  const [dim, setDim] = useState(null);
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && <Content m={data.retest_matrix || {}} dim={dim} setDim={setDim} />}
      </Guarded>
    </Page>
  );
}

function Content({ m, dim, setDim }) {
  const dims = Object.keys(m);
  if (!dims.length) return <Card>재검사된 Fail 표본이 없습니다.</Card>;
  const cur = dim && m[dim] ? dim : dims[0];
  return (
    <>
      <Card className="mb-4 bg-brand-light border-brand-border">
        <p className="text-[13px] text-ink-sub">
          재검사는 <b>'정상' 확정이 아니라 재현성 신호</b>입니다. <b>Fail→Pass</b> 높으면 접촉/일시 노이즈 후보,
          <b> Fail→Fail</b> 높으면 제품/조건/공정성 후보입니다. 원인은 확정하지 않습니다.
        </p>
      </Card>
      <div className="flex flex-wrap gap-2 mb-4">
        {dims.map((d) => (
          <button key={d} onClick={() => setDim(d)}
            className={`h-9 px-4 rounded-btn text-[13px] font-semibold transition-colors
              ${cur === d ? "bg-brand text-white" : "bg-white border border-line text-ink-sub hover:bg-app"}`}>
            {d}
          </button>
        ))}
      </div>
      <Card>
        <DataTable
          columns={[
            { key: "group", label: "그룹" },
            { key: "retested", label: "재검사수", align: "right", render: (r) => r.retested.toLocaleString() },
            { key: "fail_to_pass", label: "Fail→Pass", align: "right", render: (r) => r.fail_to_pass + "%" },
            { key: "fail_to_fail", label: "Fail→Fail", align: "right", render: (r) => r.fail_to_fail + "%" },
            { key: "원인 후보", label: "원인 후보", render: (r) => <Badge tone={TONE(r["원인 후보"])}>{r["원인 후보"]}</Badge> },
            { key: "다음 검증", label: "다음 검증" },
          ]}
          rows={m[cur]} rowKey="group" />
      </Card>
    </>
  );
}
