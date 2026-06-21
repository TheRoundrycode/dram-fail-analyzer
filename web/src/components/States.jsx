// 로딩 스켈레톤 / 에러 상태.
export function Skeleton() {
  return (
    <div className="animate-pulse space-y-4">
      <div className="grid grid-cols-4 gap-4">
        {[0, 1, 2, 3].map((i) => <div key={i} className="h-28 rounded-card bg-white border border-line" />)}
      </div>
      <div className="h-72 rounded-card bg-white border border-line" />
    </div>
  );
}

export function ErrorState({ message }) {
  return (
    <div className="card border-red-200 bg-red-50">
      <div className="text-danger font-semibold mb-1">데이터를 불러오지 못했습니다</div>
      <div className="text-[13px] text-ink-sub">{message}</div>
      <div className="text-[12px] text-ink-muted mt-2">FastAPI 백엔드(uvicorn api.main:app --port 8000)가 실행 중인지 확인하세요.</div>
    </div>
  );
}

export function Guarded({ loading, error, children }) {
  if (loading) return <Skeleton />;
  if (error) return <ErrorState message={error} />;
  return children;
}
