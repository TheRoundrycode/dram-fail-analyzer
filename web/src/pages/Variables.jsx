// 4) 변수별 불량률 — 탭 + 좌 막대그래프 / 우 상세 테이블.
import { useState } from "react";
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, DataTable, Page, Badge, Section } from "../components/ui.jsx";
import { VarBar } from "../components/charts.jsx";

const TABS = [
  ["lot_id", "Lot별"], ["wafer_id", "Wafer별"], ["zone", "위치별"],
  ["test_item", "Test Item별"], ["temperature", "온도별"], ["voltage", "전압별"],
  ["tester_id", "Tester별"],
];

export default function Variables() {
  const { data, loading, error } = useData();
  const [tab, setTab] = useState("lot_id");
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && (
          <>
            <div className="flex flex-wrap gap-2 mb-4">
              {TABS.map(([k, label]) => (
                <button key={k} onClick={() => setTab(k)}
                  className={`h-9 px-4 rounded-btn text-[13px] font-semibold transition-colors
                    ${tab === k ? "bg-brand text-white" : "bg-white border border-line text-ink-sub hover:bg-app"}`}>
                  {label}
                </button>
              ))}
            </div>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <Card>
                <h3 className="text-[14px] font-semibold mb-3">Top 불량률 (기준선 3%)</h3>
                <VarBar data={data.by_var[tab].slice(0, 10)} baseline={3.0} />
              </Card>
              <Card>
                <h3 className="text-[14px] font-semibold mb-3">상세 데이터</h3>
                <DataTable
                  columns={[
                    { key: "group", label: "그룹" },
                    { key: "n", label: "표본", align: "right", render: (r) => r.n.toLocaleString() },
                    { key: "fail_rate", label: "불량률", align: "right", render: (r) => r.fail_rate + "%" },
                    { key: "lift", label: "Lift", align: "right",
                      render: (r) => <Badge tone={r.lift >= 1.5 ? "danger" : "muted"}>{r.lift}</Badge> },
                  ]}
                  rows={data.by_var[tab].slice(0, 10)} rowKey="group" />
              </Card>
            </div>

            {data.confidence?.length > 0 && <Confidence rows={data.confidence} />}
          </>
        )}
      </Guarded>
    </Page>
  );
}

// 통계 신뢰도 — 변수별 최고 그룹의 Wilson CI + 신뢰 판정(표본 부족 과대해석 방지).
function Confidence({ rows }) {
  const tone = (v) => (v.includes("신뢰 가능") ? "ok" : v.includes("부족") ? "muted" : "warn");
  return (
    <Section title="통계 신뢰도 · 최소 표본">
      <Card>
        <p className="text-[13px] text-ink-sub mb-3">
          불량률이 높아도 표본이 적으면 신뢰구간(<b>Wilson CI</b>)이 넓어 판단을 보류합니다. 데이터 해석의 절제.
        </p>
        <DataTable
          columns={[
            { key: "변수", label: "변수" },
            { key: "최고 그룹", label: "최고 그룹", render: (r) => <span className="font-semibold">{r["최고 그룹"]}</span> },
            { key: "표본", label: "표본", align: "right", render: (r) => r["표본"].toLocaleString() },
            { key: "불량률", label: "불량률", align: "right", render: (r) => r["불량률"] + "%" },
            { key: "ci", label: "95% CI", align: "right", render: (r) => `${r["CI하한"]}~${r["CI상한"]}%` },
            { key: "신뢰 판정", label: "신뢰 판정", render: (r) => <Badge tone={tone(r["신뢰 판정"])}>{r["신뢰 판정"]}</Badge> },
          ]}
          rows={rows} rowKey="변수" />
      </Card>
    </Section>
  );
}
