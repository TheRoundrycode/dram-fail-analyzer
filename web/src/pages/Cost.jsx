// 8) 예상 비용 효과 — 총 절감 KPI + breakdown 막대 + 항목별 표.
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, KPI, Page, DataTable } from "../components/ui.jsx";
import { CostBars } from "../components/charts.jsx";
import { won } from "../lib/format.js";

export default function Cost() {
  const { data, loading, error } = useData();
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && <Content c={data.cost} />}
      </Guarded>
    </Page>
  );
}

function Content({ c }) {
  const bars = [
    { label: "현재 손실", value: c.current_loss, kind: "bar" },
    { label: "조치 후 손실", value: c.after_loss, kind: "bar" },
    { label: "절감 효과", value: c.total, kind: "total" },
  ];
  const rows = [
    { item: "예상 Yield 절감", val: c.yield_saving },
    { item: "고객 리스크 감소", val: c.risk_cut },
    { item: "추가 검사 비용", val: -c.screening },
    { item: "테스트 시간 비용", val: -c.test_time },
    { item: "총 예상 효과", val: c.total },
  ];
  return (
    <>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-4">
        <KPI idx={0} label="총 예상 절감 효과" value={c.total} suffix="원" />
        <KPI idx={1} label="현재 예상 손실" value={c.current_loss} suffix="원" tone="danger" />
        <KPI idx={2} label="조치 후 예상 손실" value={c.after_loss} suffix="원" />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <h3 className="text-[14px] font-semibold mb-3">비용 절감 Breakdown</h3>
          <CostBars data={bars} />
        </Card>
        <Card>
          <h3 className="text-[14px] font-semibold mb-3">항목별 상세</h3>
          <DataTable
            columns={[
              { key: "item", label: "항목" },
              { key: "val", label: "금액", align: "right", render: (r) => <span className={r.val < 0 ? "text-danger" : ""}>{won(r.val)}</span> },
            ]}
            rows={rows} rowKey="item" />
          <p className="text-[11px] text-ink-muted mt-3">※ 실제 기업 원가가 아닌 가정값 기반 추정치입니다.</p>
        </Card>
      </div>
    </>
  );
}
