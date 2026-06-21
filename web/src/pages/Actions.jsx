// 7) 조치 전략 — 즉시/추가검증/근본/Python자동화 4개 카드(아이콘·색상·불릿).
import { Zap, Search, Wrench, Cpu } from "lucide-react";
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, Page, Section, DataTable, Badge } from "../components/ui.jsx";
import { confColor } from "../lib/format.js";

const AUTO = [
  "조건별 불량률 추세 자동 감시",
  "조치 전후 효과 자동 비교",
  "반복 발생 조건 자동 리포트",
  "재발 감시 룰 기반 경고 생성",
];

function uniq(rows, key) {
  return [...new Set(rows.map((r) => r[key]).filter(Boolean))];
}

export default function Actions() {
  const { data, loading, error } = useData();
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <Block icon={Zap} color="text-danger" bg="bg-red-50" title="즉시 조치 (Short-term)"
              items={uniq(data.solvability, "immediate")} desc="고객 유출 차단이 목적" />
            <Block icon={Search} color="text-warn" bg="bg-amber-50" title="추가 검증 (Mid-term)"
              items={uniq(data.solvability, "verify")} desc="원인 가설 신뢰도 향상" />
            <Block icon={Wrench} color="text-ok" bg="bg-emerald-50" title="근본 조치 (Long-term)"
              items={uniq(data.solvability, "root")} desc="반복 원인 축소" />
            <Block icon={Cpu} color="text-brand" bg="bg-brand-light" title="Python 자동화 가능 항목"
              items={AUTO} desc="재발 방지 자동화" />
          </div>
        )}
      </Guarded>
      {data?.verify_plan?.length > 0 && (
        <Section title="다음 검증 계획">
          <Card>
            <p className="text-[13px] text-ink-sub mb-3">
              원인을 <b>단정하지 않고</b>, 상위 가설별로 다음에 수행할 실험·검증 질문을 제시합니다.
            </p>
            <DataTable
              columns={[
                { key: "우선순위", label: "순위", render: (r) => <span className="font-bold text-brand">{r["우선순위"]}</span> },
                { key: "원인 가설", label: "원인 가설", render: (r) => <span className="font-semibold">{r["원인 가설"]}</span> },
                { key: "확신도", label: "확신도", render: (r) => <Badge tone={confColor(r["확신도"])}>{r["확신도"]}</Badge> },
                { key: "다음 검증", label: "다음 검증" },
              ]}
              rows={data.verify_plan} />
          </Card>
        </Section>
      )}
    </Page>
  );
}

function Block({ icon: Icon, color, bg, title, desc, items }) {
  return (
    <Card hover>
      <div className="flex items-center gap-2 mb-1">
        <span className={`${bg} ${color} p-1.5 rounded-lg`}><Icon size={18} /></span>
        <h3 className="text-[15px] font-bold text-ink">{title}</h3>
      </div>
      <p className="text-[12px] text-ink-muted mb-3 ml-9">{desc}</p>
      <ul className="space-y-2">
        {items.map((t, i) => (
          <li key={i} className="flex gap-2 text-[13px] text-ink-sub">
            <span className={`mt-1.5 w-1.5 h-1.5 rounded-full shrink-0 ${color.replace("text", "bg")}`} />
            {t}
          </li>
        ))}
      </ul>
    </Card>
  );
}
