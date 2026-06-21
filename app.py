"""DRAM Fail Analyzer — Streamlit 진입점 (Phase 1).
UI는 계산하지 않는다. analyze() 결과 객체만 받아 그린다(optimization.md §4)."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

import streamlit as st

from src.analysis.classify import classify
from src.analysis.confidence import reliability
from src.analysis.confounding import confounding
from src.analysis.engine import analyze, VARS
from src.analysis.hypothesis import score, trace
from src.analysis.interaction import interaction
from src.analysis.monitor import action_effect, recurrence
from src.analysis.planner import plan
from src.analysis.retest import transition
from src.analysis.spc import control_chart
from src.analysis.wafermap import wafermap
from src.ai.insight import insight
from src.common.charts import bar_top, bar_values, control, heatmap, line_trend
from src.common.config_loader import load as cfg
from src.cost.model import cost_effect
from src.data.loader import load, prepare
from src.data.sample import generate
from src.io_analysis.io import candidates as io_candidates
from src.report.builder import collect
from src.report.excel import write_excel
from src.report.pdf import build_pdf

st.set_page_config(page_title="DRAM Fail Analyzer", layout="wide")
LABELS = cfg("labels")["columns"]
BASE = cfg("thresholds")["baseline_fail_rate"]

st.title("DRAM Fail Analyzer")
st.caption("DRAM 테스트 불량 분석 및 원인 가설 분류 시스템 · 가상 데이터 전용")

up = st.file_uploader("테스트 데이터 CSV 업로드", type="csv")
use_sample = st.button("샘플 데이터로 분석")

if up is None and not use_sample:
    st.info("CSV를 업로드하거나 '샘플 데이터로 분석'을 누르세요. 가상/익명 CSV만 사용하세요.")
    st.stop()

try:
    df = prepare(generate()) if use_sample else load(up)
    res = analyze(df)
except (ValueError, FileNotFoundError) as e:
    st.error(f"데이터 처리 실패: {e}")
    st.stop()

for w in res.warnings:
    st.warning(w)

k = st.columns(4)
k[0].metric("전체 테스트 수", f"{res.n_total:,}")
k[1].metric("현재 불량률", f"{res.fail_rate}%")
k[2].metric("이상 감지 구간", int(res.trend["spike"].sum()))
k[3].metric("정상률", f"{res.pass_rate}%")

st.plotly_chart(
    line_trend(res.trend, "test_date", "fail_rate", BASE, "날짜별 불량률 추이(%)"),
    use_container_width=True)

# ── SPC 관리도 (정상/이상 변동 구분 — 관리한계는 통계 기준) ──
spc = control_chart(res)
if spc:
    st.subheader("SPC 관리도 (p-chart)")
    st.caption("날짜별 불량률이 정상 변동인지 이상 변동인지 구분합니다. 관리한계는 통계 기준이며 실제 공정 관리 기준이 아닙니다.")
    st.plotly_chart(control(spc["chart"], "불량률 관리도 (중심선·UCL·LCL)"), use_container_width=True)
    st.dataframe(spc["signals"], use_container_width=True, hide_index=True)

st.subheader("변수별 불량률")
for tab, col in zip(st.tabs([LABELS.get(c, c) for c in VARS]), VARS):
    with tab:
        g = res.by_var[col]
        st.plotly_chart(
            bar_top(g, col, "fail_rate", BASE, title=f"{LABELS.get(col, col)} Top10 불량률(%)"),
            use_container_width=True)
        st.dataframe(g, use_container_width=True)

# ── I/O·접점 이상 후보 (선택 컬럼 있을 때만) ──
io_tbls, io_cands = io_candidates(df, res)
if io_cands is not None:
    st.subheader("I/O·접점 이상 후보 탐지")
    st.caption("물리적 고장 확정이 아니라 추가 검증이 필요한 후보를 제안합니다.")
    st.dataframe(io_cands, use_container_width=True)
    for tab, c in zip(st.tabs([LABELS.get(k, k) for k in io_tbls]), io_tbls):
        with tab:
            st.plotly_chart(bar_top(io_tbls[c], c, "fail_rate", BASE,
                            title=f"{c}별 불량률(%)"), use_container_width=True)

# ── 통계 신뢰도 (Wilson CI · 표본 부족 과대해석 방지) ──
st.subheader("통계 신뢰도 · 최소 표본")
st.caption("불량률이 높아도 표본이 적으면 신뢰구간이 넓어 판단을 보류합니다. 데이터 해석의 절제.")
st.dataframe(reliability(res), use_container_width=True, hide_index=True)

# ── 복합 조건 분석 · Interaction Score ──
singles_df, combo = interaction(df, res.fail_rate)
st.subheader("복합 조건 분석 · Interaction Score")
st.caption("조합 조건이 단일 조건보다 강하게 튀면 복합 원인(H6) 후보입니다.")
ic = st.columns(3)
ic[0].metric("조합 불량률", f"{combo['불량률']}%")
ic[1].metric("Interaction Score", combo["interaction"])
ic[2].metric("판정", combo["판정"])
st.plotly_chart(bar_values(
    list(singles_df["조건"]) + ["조합(전체)"],
    list(singles_df["불량률"]) + [combo["불량률"]],
    title="단일 vs 조합 불량률(%)"), use_container_width=True)
st.dataframe(singles_df, use_container_width=True)

# ── 원인 가설 Ranking (가능성 점수 — 확정 아님) ──
ranked = score(df, res)
cls = classify(ranked)
st.subheader("원인 가설 Ranking")
st.caption("원인은 확정값이 아니라 가능성 점수·확신도입니다.")
st.dataframe(ranked.rename(columns={
    "code": "코드", "hypothesis": "원인 가설", "possibility": "가능성 점수",
    "confidence": "확신도", "impact": "영향도", "total": "전체 점수", "basis": "근거"}),
    use_container_width=True)

# ── Evidence Trace (점수 산출 근거 — 원인 확정 아님) ──
st.subheader("Evidence Trace")
st.caption("원인을 확정하지 않고, 각 가설 점수에 어떤 증거가 얼마나 기여했는지(근거)를 설명합니다.")
tr = trace(df, res)
tr_codes = list(ranked["code"])
sel = st.selectbox("가설 선택", tr_codes,
                   format_func=lambda c: f"{c} · {ranked.set_index('code').loc[c, 'hypothesis']}")
st.dataframe(tr[tr["code"] == sel].rename(columns={
    "evidence": "증거", "strength": "강도", "coverage": "포괄도",
    "weight": "가중치", "contribution": "기여도"})[["증거", "강도", "포괄도", "가중치", "기여도"]],
    use_container_width=True)

# ── Confounding Check (교란 변수 배제 — 단정 회피) ──
cf = confounding(df, res)
if not cf.empty:
    st.subheader("Confounding Check · 교란 변수 점검")
    st.caption("한 조건이 진짜 신호인지, 다른 변수에 끌려 올라간 것인지 점검합니다(직접표준화). 원인을 단정하지 않고 교란을 배제합니다.")
    st.dataframe(cf, use_container_width=True, hide_index=True)

# ── 해결 가능성 분류 + 조치 전략 ──
st.subheader("해결 가능성 분류 · 조치 전략")
for _, r in cls.iterrows():
    with st.expander(f"[{r['code']}] {r['hypothesis']}  ·  전체 점수 {r['total']}"):
        st.markdown(f"**해결 가능성:** {r['solvability'] or '—'}")
        st.markdown(f"- 즉시 조치: {r['immediate']}\n- 추가 검증: {r['verify']}\n"
                    f"- 근본 조치: {r['root']}\n- 재발 방지: {r['prevent']}")

# ── 조치(재검사) 전후 비교 · 재발 감시 룰 ──
st.subheader("조치 전후 비교 · 재발 감시")
ae = action_effect(df, res)
ac = st.columns(3)
ac[0].metric("조치 전 불량률", f"{ae['before_rate']}%")
ac[1].metric("조치 후 불량률", f"{ae['after_rate']}%", f"-{ae['recovered']:,}건 회복")
ac[2].metric("재검사 회복 수", f"{ae['recovered']:,}건")
rec = recurrence(df, res)
if rec.empty:
    st.success("발동된 재발 감시 경고가 없습니다.")
else:
    st.warning(f"재발 감시 경고 {len(rec)}건 발동")
    st.dataframe(rec, use_container_width=True)

# ── Wafer Map 공간 패턴 (위치 의존성 후보 — 공정 단정 아님) ──
wm = wafermap(df, res)
if wm:
    st.subheader("Wafer Map · 공간 패턴")
    st.caption("불량이 원판의 어느 위치에 몰리는지 봅니다. 위치 의존성 후보까지만 — 공정 Recipe는 단정하지 않습니다.")
    wc1, wc2 = st.columns([3, 2])
    wc1.plotly_chart(heatmap(wm["grid"], "die_x/die_y 불량률 히트맵(%)"), use_container_width=True)
    wc2.dataframe(wm["candidates"], use_container_width=True, hide_index=True)

# ── Retest Transition Matrix (재현성 신호 — 원인 확정 아님) ──
st.subheader("Retest 전환 매트릭스")
st.caption("재검사는 '정상' 확정이 아니라 재현성 신호입니다. Fail→Pass 높으면 접촉/노이즈, Fail→Fail 높으면 제품/조건 후보.")
rtm = transition(df)
if rtm:
    for tab, label in zip(st.tabs(list(rtm)), rtm):
        with tab:
            st.dataframe(rtm[label].rename(columns={
                "group": "그룹", "retested": "재검사수", "fail_to_pass": "Fail→Pass(%)",
                "fail_to_fail": "Fail→Fail(%)", "low_sample": "표본부족"}), use_container_width=True)
else:
    st.info("재검사된 Fail 표본이 없습니다.")

# ── 다음 검증 계획 (Next Verification Planner — 원인 단정 아님) ──
vp = plan(ranked)
if not vp.empty:
    st.subheader("다음 검증 계획")
    st.caption("원인을 단정하지 않고, 상위 가설별로 다음에 수행할 실험·검증 질문을 제시합니다.")
    st.dataframe(vp, use_container_width=True, hide_index=True)

# ── 예상 비용 효과 (가정값 기반 추정치) ──
st.subheader("예상 비용 효과")
st.caption("실제 기업 원가가 아닌 사용자 입력 가정값 기반 추정치입니다.")
defaults = cfg("cost_defaults")
with st.expander("비용 가정값 입력", expanded=False):
    cc = st.columns(3)
    inp = {}
    fields = [("unit_profit", "제품 1개당 기여이익(원)"), ("baseline_rate", "기준 불량률(%)"),
              ("improve_ratio", "개선 가능 비율(%)"), ("inspection_cost", "추가 검사 단가(원)"),
              ("extra_inspections", "추가 검사 건수"), ("risk_unit", "고객 리스크 단가(원)"),
              ("risk_reduce_count", "고객 불량 감소 건수"), ("lot_hold_cost", "Lot Hold 비용(원)"),
              ("test_time_unit", "테스트 1초당 비용(원)"), ("test_time_delta_s", "테스트 시간 변화(초)")]
    pct, signed = {"baseline_rate", "improve_ratio"}, {"test_time_delta_s"}
    for i, (key, label) in enumerate(fields):
        inp[key] = cc[i % 3].number_input(
            label, value=float(defaults[key]),
            min_value=None if key in signed else 0.0,
            max_value=100.0 if key in pct else None)

try:
    eff = cost_effect(res, inp)
except ValueError as e:
    st.error(str(e))
else:
    m = st.columns(4)
    m[0].metric("현재 예상 손실", f"{eff['current_loss']:,}원")
    m[1].metric("조치 후 예상 손실", f"{eff['after_loss']:,}원")
    m[2].metric("예상 절감(Yield)", f"{eff['yield_saving']:,}원")
    m[3].metric("총 예상 효과", f"{eff['total']:,}원")
    st.plotly_chart(bar_values(
        ["Yield 절감", "리스크 감소", "추가 검사", "Lot Hold", "테스트시간", "총 효과"],
        [eff["yield_saving"], eff["risk_cut"], -eff["screening"],
         -inp["lot_hold_cost"], -eff["test_time"], eff["total"]],
        title="항목별 비용 효과(원)"), use_container_width=True)

# ── AI Insight (분석 요약 해설 — 원인 확정 아님) ──
st.subheader("AI Insight")
st.caption("AI는 원인을 확정하지 않고 Python 분석 결과를 문장으로 정리합니다.")
summary, text = insight(res, ranked, combo)
st.write(text)
with st.expander("AI 입력 요약 JSON (원본 CSV 미전달)"):
    st.json(summary)

# ── 보고서 다운로드 (PDF / Excel) ──
st.subheader("보고서 다운로드")
payload = collect(df, inp)
rc = st.columns(2)
rc[0].download_button("PDF 리포트", build_pdf(payload),
                      file_name="dram_report.pdf", mime="application/pdf")
rc[1].download_button("Excel 리포트", write_excel(payload),
                      file_name="dram_report.xlsx",
                      mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
