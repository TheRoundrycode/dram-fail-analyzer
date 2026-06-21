// API 클라이언트 — dev에선 vite proxy가 /api → FastAPI(8000)로 전달.
export async function fetchSample() {
  const r = await fetch("/api/analyze/sample");
  if (!r.ok) throw new Error("분석 API 호출 실패 (" + r.status + ")");
  return r.json();
}

export async function uploadCsv(file) {
  const fd = new FormData();
  fd.append("file", file);
  const r = await fetch("/api/analyze", { method: "POST", body: fd });
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(e.detail || "업로드 분석 실패 (" + r.status + ")");
  }
  return r.json();
}

// 리포트 다운로드 — 업로드 파일이 있으면 그 파일로(POST), 없으면 샘플(GET).
// 화면에 표시된 분석과 리포트 수치를 일치시킨다(SSOT).
export async function downloadReport(kind, file) {
  const res = file
    ? await fetch(`/api/report/${kind}`, { method: "POST", body: (() => { const f = new FormData(); f.append("file", file); return f; })() })
    : await fetch(`/api/report/${kind}`);
  if (!res.ok) throw new Error("리포트 생성 실패 (" + res.status + ")");
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `dram_report.${kind === "excel" ? "xlsx" : "pdf"}`;
  a.click();
  URL.revokeObjectURL(url);
}
