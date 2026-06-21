// 2) 대시보드 — KPI 4 + 불량률 추이 line + 불량유형 donut.
import { FlaskConical, AlertTriangle, Activity, Coins } from "lucide-react";
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, KPI, Section, Page, Badge } from "../components/ui.jsx";
import { TrendLine, FailDonut, SpcChart } from "../components/charts.jsx";

export default function Dashboard() {
  const { data, loading, error } = useData();
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && <Content d={data} />}
      </Guarded>
    </Page>
  );
}

function Content({ d }) {
  const o = d.overall;
  const loss = d.cost.current_loss;
  return (
    <>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <KPI idx={0} label="전체 테스트 수" value={o.n_total} icon={FlaskConical} />
        <KPI idx={1} label="현재 불량률" value={o.fail_rate} decimals={2} suffix="%" tone="danger" icon={AlertTriangle} />
        <KPI idx={2} label="이상 감지 구간" value={o.anomaly_count} icon={Activity} />
        <KPI idx={3} label="예상 손실 금액" value={loss} suffix="원" icon={Coins} />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <Card className="lg:col-span-2">
          <Section title="불량률 추이" />
          <TrendLine data={d.trend} baseline={3.0} />
        </Card>
        <Card>
          <Section title="불량 유형 분포" />
          <FailDonut data={d.fail_code_dist} />
          <div className="mt-3 space-y-1">
            {d.fail_code_dist.map((f) => (
              <div key={f.code} className="flex justify-between text-[13px]">
                <span className="text-ink-sub">{f.code}</span>
                <span className="font-semibold">{f.count.toLocaleString()}건</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {d.spc && (
        <Section title="SPC 관리도 (p-chart)">
          <Card>
            <p className="text-[13px] text-ink-sub mb-3">
              날짜별 불량률이 정상 변동인지 이상 변동인지 구분합니다. 관리한계(UCL/LCL)는 <b>통계 기준</b>이며 실제 공정 관리 기준이 아닙니다.
            </p>
            <SpcChart data={d.spc.chart} />
            <div className="mt-3 space-y-1.5">
              {d.spc.signals.map((s, i) => (
                <div key={i} className="flex items-center gap-2 text-[13px]">
                  <Badge tone={s["판정"].includes("정상") ? "ok" : "warn"}>{s["판정"]}</Badge>
                  <span className="text-ink-sub">{s["구간"]} · {s["다음 검증"]}</span>
                </div>
              ))}
            </div>
          </Card>
        </Section>
      )}
    </>
  );
}
