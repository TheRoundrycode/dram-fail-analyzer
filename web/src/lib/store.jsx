// 분석 데이터 단일 출처(프론트 SSOT). /api/analyze/sample 1회 호출해 9화면이 공유.
import { createContext, useContext, useEffect, useState } from "react";
import { fetchSample, uploadCsv } from "./api";

const Ctx = createContext(null);
export const useData = () => useContext(Ctx);

export function DataProvider({ children }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [file, setFile] = useState(null);   // 업로드 원본(리포트 일치용). null=샘플.

  const run = async (fn) => {
    setLoading(true); setError(null);
    try { setData(await fn()); }
    catch (e) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { run(fetchSample); }, []);

  return (
    <Ctx.Provider value={{
      data, loading, error, file,
      loadSample: () => { setFile(null); return run(fetchSample); },
      loadFile: (f) => { setFile(f); return run(() => uploadCsv(f)); },
    }}>
      {children}
    </Ctx.Provider>
  );
}
