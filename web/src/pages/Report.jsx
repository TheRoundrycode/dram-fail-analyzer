// 9) 보고서 다운로드 — 좌 미리보기 + 우 설정 패널 + PDF/Excel 버튼.
import { FileDown, FileSpreadsheet } from "lucide-react";
import { useData } from "../lib/store.jsx";
import { Guarded } from "../components/States.jsx";
import { Card, Page } from "../components/ui.jsx";
import { downloadReport } from "../lib/api.js";
import { num } from "../lib/format.js";

const INCLUDE = ["요약 정보", "변수별 분석 결과", "원인 가설 Ranking", "조치 전략", "비용 효과", "I/O·접점 분석"];

export default function Report() {
  const { data, loading, error, file } = useData();
  return (
    <Page>
      <Guarded loading={loading} error={error}>
        {data && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            <Card className="lg:col-span-2">
              <h3 className="text-[14px] font-semibold mb-3">보고서 미리보기</h3>
              <div className="rounded-card border border-line bg-white p-6 shadow-card">
                <h2 className="text-center text-lg font-bold text-brand">DRAM 테스트 불량 분석 보고서</h2>
                <p className="text-center text-[12px] text-ink-muted mt-1">분석 기간 2026-06-01 ~ 06-05</p>
                <div className="grid grid-cols-3 gap-3 my-5">
                  {[["전체 테스트", num(data.overall.n_total)], ["불량률", data.overall.fail_rate + "%"],
                    ["예상 손실", num(data.cost.current_loss) + "원"]].map(([k, v]) => (
                    <div key={k} className="rounded-card bg-app p-3 text-center">
                      <div className="text-[11px] text-ink-muted">{k}</div>
                      <div className="text-[16px] font-bold mt-1">{v}</div>
                    </div>
                  ))}
                </div>
                <div className="space-y-1.5">
                  {data.hypotheses.slice(0, 4).map((h) => (
                    <div key={h.code} className="flex justify-between text-[12px] border-b border-line py-1.5">
                      <span>{h.rank}. {h.hypothesis}</span><span className="font-semibold">{h.total}</span>
                    </div>
                  ))}
                </div>
                <p className="text-[10px] text-ink-muted mt-4">가상 데이터 기반 · AI는 원인을 확정하지 않음 · 비용은 가정 추정치</p>
              </div>
            </Card>

            <Card>
              <h3 className="text-[14px] font-semibold mb-3">보고서 설정</h3>
              <label className="block text-[12px] font-semibold text-ink-sub mb-1">보고서 제목</label>
              <input className="w-full h-10 px-3 rounded-btn border border-line mb-4 text-sm" defaultValue="DRAM 테스트 불량 분석 보고서" />
              <label className="block text-[12px] font-semibold text-ink-sub mb-1">분석 기간</label>
              <input type="date" className="w-full h-10 px-3 rounded-btn border border-line mb-4 text-sm" defaultValue="2026-06-01" />
              <div className="text-[12px] font-semibold text-ink-sub mb-2">포함 항목</div>
              <div className="space-y-2 mb-5">
                {INCLUDE.map((i) => (
                  <label key={i} className="flex items-center gap-2 text-[13px] text-ink-sub">
                    <input type="checkbox" defaultChecked className="accent-brand" /> {i}
                  </label>
                ))}
              </div>
              <div className="grid grid-cols-2 gap-2">
                <button onClick={() => downloadReport("pdf", file)} className="btn bg-danger text-white hover:opacity-90"><FileDown size={16} /> PDF</button>
                <button onClick={() => downloadReport("excel", file)} className="btn bg-ok text-white hover:opacity-90"><FileSpreadsheet size={16} /> Excel</button>
              </div>
            </Card>
          </div>
        )}
      </Guarded>
    </Page>
  );
}
