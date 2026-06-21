// 3) 데이터 업로드 — 드래그앤드롭 박스 + 파일 카드 + 분석 시작 / 샘플 분석.
import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { UploadCloud, FileText, CheckCircle2 } from "lucide-react";
import { useData } from "../lib/store.jsx";
import { Card, Page } from "../components/ui.jsx";

export default function Upload() {
  const { loadFile, loadSample, error } = useData();
  const nav = useNavigate();
  const [file, setFile] = useState(null);
  const [drag, setDrag] = useState(false);
  const inputRef = useRef();

  const pick = (f) => f && setFile(f);
  const analyze = async () => { if (file) { await loadFile(file); nav("/dashboard"); } };
  const sample = async () => { await loadSample(); nav("/dashboard"); };

  return (
    <Page>
      <Card>
        <div
          onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files[0]); }}
          onClick={() => inputRef.current.click()}
          className={`cursor-pointer rounded-card border-2 border-dashed p-12 text-center transition-colors
            ${drag ? "border-brand bg-brand-light" : "border-line bg-app hover:border-brand"}`}>
          <div className="mx-auto w-12 h-12 rounded-full bg-brand text-white flex items-center justify-center mb-3">
            <UploadCloud size={22} />
          </div>
          <p className="font-semibold text-ink">CSV 파일을 드래그하거나 클릭하여 업로드하세요</p>
          <p className="text-[12px] text-ink-muted mt-1">지원 파일: CSV (최대 100MB) · 가상/익명 데이터만 사용</p>
          <input ref={inputRef} type="file" accept=".csv" hidden onChange={(e) => pick(e.target.files[0])} />
        </div>

        {file && (
          <div className="mt-4 flex items-center justify-between rounded-card border border-line p-3">
            <div className="flex items-center gap-3">
              <FileText className="text-brand" size={20} />
              <div>
                <div className="text-[13px] font-semibold">{file.name}</div>
                <div className="text-[12px] text-ink-muted">{(file.size / 1e6).toFixed(2)} MB</div>
              </div>
            </div>
            <span className="flex items-center gap-1 text-ok text-[12px] font-semibold"><CheckCircle2 size={14} /> 업로드 완료</span>
          </div>
        )}
        {error && <div className="mt-3 text-[13px] text-danger">{error}</div>}

        <div className="flex gap-3 mt-5">
          <button className="btn-primary flex-1" disabled={!file} onClick={analyze}
            style={{ opacity: file ? 1 : 0.5 }}>분석 시작</button>
          <button className="btn-ghost" onClick={sample}>샘플 데이터로 분석</button>
        </div>
      </Card>
    </Page>
  );
}
