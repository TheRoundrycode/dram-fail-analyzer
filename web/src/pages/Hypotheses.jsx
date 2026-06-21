// 5) 원인 가설 Ranking — 표 + 근거 설명.
import { useState } from "react";
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, DataTable, Page, Badge, Section } from "../components/ui.jsx";
import { confColor } from "../lib/format.js";

export default function Hypotheses() {
  const { data, loading, error } = useData();
  const [sel, setSel] = useState(null);
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && (
          <>
            <Card className="mb-4">
              <DataTable
                columns={[
                  { key: "rank", label: "순위", render: (r) => <span className="font-bold text-brand">{r.rank}</span> },
                  { key: "hypothesis", label: "원인 가설", render: (r) => <span className="font-semibold">{r.hypothesis}</span> },
                  { key: "possibility", label: "가능성 점수", align: "right" },
                  { key: "confidence", label: "확신도", render: (r) => <Badge tone={confColor(r.confidence)}>{r.confidence}</Badge> },
                  { key: "impact", label: "영향도", align: "right" },
                  { key: "total", label: "전체 점수", align: "right", render: (r) => <span className="font-bold">{r.total}</span> },
                ]}
                rows={data.hypotheses} rowKey="code" />
            </Card>
            <Card className="bg-brand-light border-brand-border">
              <div className="text-[13px] text-ink-sub leading-relaxed">
                <b className="text-ink">가능성 점수</b>는 데이터 패턴·재판정·변수 간 상관관계를 종합해 산출한 값입니다.
                높은 점수일수록 해당 원인 가설이 실제 원인일 <b>가능성</b>이 높음을 의미하며, <b>확정값이 아닙니다</b>.
                상위 근거: {data.hypotheses[0]?.basis}
              </div>
            </Card>

            <EvidenceTrace trace={data.evidence_trace} hyps={data.hypotheses}
              sel={sel ?? data.hypotheses[0]?.code} setSel={setSel} />

            {data.confounding?.length > 0 && <Confounding rows={data.confounding} />}
          </>
        )}
      </Guarded>
    </Page>
  );
}

// Confounding Check — 신호가 진짜인지 교란변수에 끌려 올라간 것인지(단정 회피).
function Confounding({ rows }) {
  const tone = (v) => (v.includes("단독") ? "info" : v.includes("혼재") ? "warn" : "muted");
  return (
    <Section title="Confounding Check · 교란 변수 점검">
      <Card>
        <p className="text-[13px] text-ink-sub mb-3">
          한 조건이 진짜 신호인지, 다른 변수에 끌려 올라간 것인지 <b>직접표준화</b>로 점검합니다.
          보정 lift가 유지되면 단독 신호, 1 근처로 무너지면 교란변수로 설명됩니다. <b>원인을 단정하지 않습니다.</b>
        </p>
        <DataTable
          columns={[
            { key: "의심 신호", label: "의심 신호", render: (r) => <span className="font-semibold">{r["의심 신호"]}</span> },
            { key: "교란 변수", label: "교란 변수" },
            { key: "단순 lift", label: "단순 lift", align: "right" },
            { key: "보정 lift", label: "보정 lift", align: "right" },
            { key: "판정", label: "판정", render: (r) => <Badge tone={tone(r["판정"])}>{r["판정"]}</Badge> },
            { key: "다음 검증", label: "다음 검증" },
          ]}
          rows={rows} rowKey="의심 신호" />
      </Card>
    </Section>
  );
}

// Evidence Trace — 가설 점수의 산출 근거(원인 확정 아님). 가설 선택 시 기여도 막대로 표시.
function EvidenceTrace({ trace, hyps, sel, setSel }) {
  const rows = trace.filter((r) => r.code === sel);
  const max = Math.max(1, ...rows.map((r) => r.contribution));
  return (
    <Section title="Evidence Trace">
      <Card>
        <p className="text-[13px] text-ink-sub mb-3">
          원인을 <b>확정하지 않고</b>, 각 가설 점수에 어떤 증거가 얼마나 기여했는지(근거)를 설명합니다.
        </p>
        <div className="flex flex-wrap gap-2 mb-4">
          {hyps.map((h) => (
            <button key={h.code} onClick={() => setSel(h.code)}
              className={`h-8 px-3 rounded-btn text-[12px] font-semibold transition-colors
                ${sel === h.code ? "bg-brand text-white" : "bg-white border border-line text-ink-sub hover:bg-app"}`}>
              {h.code}
            </button>
          ))}
        </div>
        <DataTable
          columns={[
            { key: "evidence", label: "증거" },
            { key: "strength", label: "강도", align: "right" },
            { key: "coverage", label: "포괄도", align: "right" },
            { key: "weight", label: "가중치", align: "right" },
            { key: "contribution", label: "기여도", render: (r) => (
              <div className="flex items-center gap-2">
                <div className="flex-1 h-2 rounded-full bg-app overflow-hidden">
                  <div className="h-full bg-brand rounded-full transition-all" style={{ width: `${(r.contribution / max) * 100}%` }} />
                </div>
                <span className="tabular-nums text-[12px] w-10 text-right">{r.contribution}</span>
              </div>
            ) },
          ]}
          rows={rows} rowKey="evidence" />
      </Card>
    </Section>
  );
}
