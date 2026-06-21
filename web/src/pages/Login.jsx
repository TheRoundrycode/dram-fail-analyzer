// 1) 로그인 — 좌측 네이비 패널 + 중앙 정렬 카드(인증 없음, 데모용 → 대시보드 이동).
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Activity } from "lucide-react";

export default function Login() {
  const nav = useNavigate();
  const submit = (e) => { e.preventDefault(); nav("/dashboard"); };
  return (
    <div className="min-h-screen flex">
      <div className="hidden md:flex w-[40%] bg-navy-950 text-white flex-col justify-between p-10">
        <div className="flex items-center gap-2">
          <span className="bg-brand p-2 rounded-lg"><Activity size={20} /></span>
          <span className="font-bold text-lg">DRAM Fail Analyzer</span>
        </div>
        <div>
          <h2 className="text-2xl font-bold leading-snug">DRAM 테스트 불량 분석<br />및 원인 가설 분류 시스템</h2>
          <p className="text-slate-400 text-sm mt-3 leading-relaxed">
            불량이 언제·어디서·어떤 조건에서 집중되는지 분석하고<br />원인 가설과 해결 가능성·비용 효과를 시각화합니다.
          </p>
        </div>
        <p className="text-[11px] text-slate-500">가상 데이터 기반 · 포트폴리오 데모</p>
      </div>

      <div className="flex-1 flex items-center justify-center bg-app p-6">
        <motion.form onSubmit={submit} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4 }} className="card w-full max-w-sm">
          <h1 className="text-[22px] font-bold text-brand text-center">DRAM Fail Analyzer</h1>
          <p className="text-[13px] text-ink-sub text-center mt-1 mb-6">DRAM 테스트 불량 분석 및 원인 가설 분류 시스템</p>
          <label className="block text-[13px] font-semibold text-ink-sub mb-1">아이디</label>
          <input className="w-full h-10 px-3 rounded-btn border border-line mb-4 text-sm focus:border-brand outline-none" placeholder="아이디를 입력하세요" defaultValue="pe_demo" />
          <label className="block text-[13px] font-semibold text-ink-sub mb-1">비밀번호</label>
          <input type="password" className="w-full h-10 px-3 rounded-btn border border-line mb-4 text-sm focus:border-brand outline-none" placeholder="비밀번호를 입력하세요" defaultValue="demo" />
          <label className="flex items-center gap-2 text-[13px] text-ink-sub mb-5">
            <input type="checkbox" defaultChecked className="accent-brand" /> 아이디 저장
          </label>
          <button className="btn-primary w-full">로그인</button>
        </motion.form>
      </div>
    </div>
  );
}
