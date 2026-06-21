"""핵심 분석 엔진: 전체 불량률·날짜별 추세·변수별 불량률·Lift.
모든 변수는 단일 함수 fail_rate_by 로 처리(변수별 복붙 금지, optimization.md §1)."""
from src.common.config_loader import load as cfg
from src.common.safe_math import rate
from src.common.schema import AnalysisResult

# 변수별 분석 대상 (표시명은 config/labels.yaml).
# retest_result는 pass_fail의 후행 결과라 불량률 그룹화가 무의미 → 재검사 전용 지표는 Phase 2.
VARS = ["lot_id", "wafer_id", "zone", "test_item",
        "temperature", "voltage", "tester_id"]


def _grouped(df, key):
    """key별 표본 수·Fail 수·불량률(%). groupby 집계(빈 그룹 없음→0 나눗셈 불가)."""
    g = df.groupby(key, sort=False)["is_fail"].agg(n="size", fails="sum").reset_index()
    g["fail_rate"] = (g["fails"] / g["n"] * 100).round(2)
    return g


def overall(df):
    n, f = len(df), int(df["is_fail"].sum())
    return n, f, round(rate(f, n), 2), round(rate(n - f, n), 2)


def trend(df, spike_ratio):
    # delta·spike는 시간 순서에 의존 → 반드시 날짜순 정렬(업로드 CSV 순서 무관하게).
    t = _grouped(df, df["test_date"].dt.date).sort_values("test_date").reset_index(drop=True)
    t["delta"] = t["fail_rate"].diff().round(2)
    base = t["fail_rate"].shift()
    t["spike"] = (t["fail_rate"] >= base * spike_ratio) & base.notna()
    return t


def fail_rate_by(df, col, avg, min_n):
    g = _grouped(df, col)
    g["lift"] = (g["fail_rate"] / avg).round(2) if avg else 0.0
    g["low_sample"] = g["n"] < min_n
    return g.sort_values("fail_rate", ascending=False).reset_index(drop=True)


def analyze(df):
    """정제 DataFrame → 표준 분석 결과 객체. 한 번 계산해 모든 화면이 공유."""
    th = cfg("thresholds")
    n, f, fr, pr = overall(df)
    tr = trend(df, th["trend_spike_ratio"])
    by = {c: fail_rate_by(df, c, fr, th["min_sample"]) for c in VARS}
    warns = []
    if n < th["min_sample"]:
        warns.append(f"전체 표본 {n}건이 최소 {th['min_sample']}건 미만: 결과 신뢰도 낮음")
    return AnalysisResult(n, f, fr, pr, tr, by, warns)
