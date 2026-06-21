// 강화 A3) Wafer Map · 공간 패턴 — die_x/die_y 불량률 히트맵 + 위치 의존성 후보(공정 단정 아님).
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, DataTable, Page, Badge } from "../components/ui.jsx";

export default function WaferMap() {
  const { data, loading, error } = useData();
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && (data.wafermap ? <Content wm={data.wafermap} /> : <Card>die_x/die_y 좌표가 없어 Wafer Map을 그릴 수 없습니다.</Card>)}
      </Guarded>
    </Page>
  );
}

function Content({ wm }) {
  const cells = wm.grid;
  const n = Math.max(...cells.map((c) => c.x)) + 1;
  const max = Math.max(1, ...cells.map((c) => c.fail_rate));
  const at = {};
  cells.forEach((c) => { at[`${c.x},${c.y}`] = c; });
  return (
    <>
      <Card className="mb-4 bg-brand-light border-brand-border">
        <p className="text-[13px] text-ink-sub">
          불량이 원판의 어느 위치에 몰리는지 봅니다. <b>위치 의존성 후보</b>까지만 — 공정 Recipe는 단정하지 않습니다.
        </p>
      </Card>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card>
          <h3 className="text-[14px] font-semibold mb-3">die_x / die_y 불량률 히트맵</h3>
          <div className="inline-grid gap-[2px] mx-auto" style={{ gridTemplateColumns: `repeat(${n}, 1fr)` }}>
            {Array.from({ length: n }).flatMap((_, y) =>
              Array.from({ length: n }).map((__, x) => {
                const c = at[`${x},${y}`];
                const t = c ? c.fail_rate / max : 0;
                return (
                  <div key={`${x},${y}`} title={c ? `(${x},${y}) ${c.fail_rate}% · n=${c.n}` : "데이터 없음"}
                    className="w-[18px] h-[18px] rounded-[3px]"
                    style={{ background: c ? `rgba(37,99,235,${0.1 + 0.9 * t})` : "#F1F5F9" }} />
                );
              })
            )}
          </div>
          <p className="text-[11px] text-ink-muted mt-3">진할수록 불량률 높음. 가장자리 집중·특정 라인·국소 cluster를 본다.</p>
        </Card>
        <Card>
          <h3 className="text-[14px] font-semibold mb-3">공간 패턴 후보</h3>
          <DataTable
            columns={[
              { key: "원인 후보", label: "원인 후보", render: (r) => <span className="font-semibold">{r["원인 후보"]}</span> },
              { key: "신호", label: "신호", render: (r) => <Badge tone={r["신호"] === "높음" ? "danger" : "muted"}>{r["신호"]}</Badge> },
              { key: "근거", label: "근거" },
              { key: "다음 검증", label: "다음 검증" },
            ]}
            rows={wm.candidates} rowKey="원인 후보" />
        </Card>
      </div>
    </>
  );
}
