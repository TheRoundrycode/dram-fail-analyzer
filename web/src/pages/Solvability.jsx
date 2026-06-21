// 6) 해결 가능성 분류 — A~E 5개 tint 카드(해당 원인 수 + 대표 조치).
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, Page } from "../components/ui.jsx";

const CLASSES = [
  { key: "A", name: "PE 단독 조치 가능", tint: "bg-emerald-50 border-emerald-200", dot: "bg-ok" },
  { key: "B", name: "PE 즉시 차단 가능", tint: "bg-amber-50 border-amber-200", dot: "bg-warn" },
  { key: "C", name: "협업 필요", tint: "bg-blue-50 border-brand-border", dot: "bg-brand" },
  { key: "D", name: "판단 불가", tint: "bg-slate-50 border-line", dot: "bg-ink-muted" },
  { key: "E", name: "PE 단독 근본 해결 불가", tint: "bg-red-50 border-red-200", dot: "bg-danger" },
];

export default function Solvability() {
  const { data, loading, error } = useData();
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && (
          <>
            <div className="grid grid-cols-1 md:grid-cols-3 xl:grid-cols-5 gap-4 mb-6">
              {CLASSES.map((c) => {
                const hits = data.solvability.filter((s) => s.solvability.includes(c.key + "."));
                const rep = hits[0];
                return (
                  <div key={c.key} className={`rounded-card border p-5 ${c.tint}`}>
                    <div className="flex items-center gap-2 mb-3">
                      <span className={`w-2.5 h-2.5 rounded-full ${c.dot}`} />
                      <span className="text-[13px] font-bold text-ink">{c.key}. {c.name}</span>
                    </div>
                    <div className="text-[28px] font-bold text-ink">{hits.length}<span className="text-[14px] font-medium text-ink-muted ml-1">건</span></div>
                    <div className="text-[12px] text-ink-sub mt-2 leading-relaxed min-h-[32px]">
                      {rep ? "대표 조치: " + rep.immediate : "해당 없음"}
                    </div>
                  </div>
                );
              })}
            </div>
            <Card>
              <h3 className="text-[14px] font-semibold mb-3">가설별 해결 가능성</h3>
              <div className="space-y-2">
                {data.solvability.map((s) => (
                  <div key={s.code} className="flex items-center justify-between border-b border-line py-2 last:border-0">
                    <span className="text-[13px] font-semibold">[{s.code}] {s.hypothesis}</span>
                    <span className="text-[12px] text-ink-sub">{s.solvability}</span>
                  </div>
                ))}
              </div>
            </Card>
          </>
        )}
      </Guarded>
    </Page>
  );
}
