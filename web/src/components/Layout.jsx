// 앱 셸 — 네이비 사이드바(220px) + 상단바(제목·breadcrumb) + 콘텐츠(Outlet).
import { NavLink, Outlet, useLocation } from "react-router-dom";
import {
  LayoutDashboard, Upload, BarChart3, ListOrdered, Layers,
  Wrench, Coins, FileDown, Activity, RefreshCw, Grid3x3,
} from "lucide-react";

export const NAV = [
  { to: "/dashboard", label: "대시보드", icon: LayoutDashboard, title: "대시보드" },
  { to: "/upload", label: "데이터 업로드", icon: Upload, title: "데이터 업로드" },
  { to: "/variables", label: "변수별 불량률", icon: BarChart3, title: "변수별 불량률 분석" },
  { to: "/wafermap", label: "Wafer Map", icon: Grid3x3, title: "Wafer Map · 공간 패턴" },
  { to: "/hypotheses", label: "원인 가설", icon: ListOrdered, title: "원인 가설 Ranking" },
  { to: "/retest", label: "재검사 매트릭스", icon: RefreshCw, title: "Retest 전환 매트릭스" },
  { to: "/solvability", label: "해결 가능성", icon: Layers, title: "해결 가능성 분류" },
  { to: "/actions", label: "조치 전략", icon: Wrench, title: "조치 전략 및 대처 방안" },
  { to: "/cost", label: "비용 효과", icon: Coins, title: "예상 비용 효과" },
  { to: "/report", label: "보고서", icon: FileDown, title: "보고서 다운로드" },
];

function Sidebar() {
  return (
    <aside className="w-[220px] shrink-0 bg-navy-950 min-h-screen flex flex-col fixed">
      <div className="h-16 flex items-center gap-2 px-5 text-white">
        <span className="bg-brand p-1.5 rounded-lg"><Activity size={18} /></span>
        <span className="font-bold text-[15px] tracking-tight">DRAM Fail Analyzer</span>
      </div>
      <nav className="px-3 mt-2 space-y-1">
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to}
            className={({ isActive }) => `nav-item ${isActive ? "nav-active" : ""}`}>
            <n.icon size={18} /> {n.label}
          </NavLink>
        ))}
      </nav>
      <div className="mt-auto p-4 text-[11px] text-slate-500 leading-relaxed">
        가상 데이터 전용 · 원인은 가능성 점수
      </div>
    </aside>
  );
}

export default function Layout() {
  const { pathname } = useLocation();
  const cur = NAV.find((n) => pathname.startsWith(n.to));
  return (
    <div className="min-h-screen bg-app">
      <Sidebar />
      <div className="pl-[220px]">
        <header className="h-16 bg-white border-b border-line flex items-center justify-between px-6 sticky top-0 z-10">
          <div>
            <div className="text-[11px] text-ink-muted">홈 / {cur?.title}</div>
            <h1 className="text-[20px] font-bold text-ink leading-tight">{cur?.title}</h1>
          </div>
          <div className="text-[12px] text-ink-muted">분석 기준일 2026-06-18</div>
        </header>
        <main className="max-w-content mx-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
