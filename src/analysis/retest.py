"""Retest Transition Matrix (advanced_plan §C). 재검사 Fail→Pass / Fail→Fail 전환을
원인 후보별로 본다. Retest는 '정상' 확정이 아니라 재현성 신호로만 사용(원인 단정 금지).
정제 df(SSOT)만 사용. 결과는 '원인 후보 / 증거 / 다음 검증' 구조."""
import pandas as pd

from src.common.config_loader import load as cfg
from src.common.safe_math import safe_div

# (그룹 컬럼, 표시명) — overall은 전체 1행
DIMS = [("__all__", "전체"), ("tester_id", "장비"), ("socket_id", "소켓"),
        ("fail_code", "불량코드"), ("test_item", "테스트항목")]


def _interpret(fail_to_pass, fail_to_fail, low, th):
    """전환율 → (원인 후보, 다음 검증). 재현성 신호로만 해석."""
    if low:
        return "표본 부족 — 판단 보류", "표본 확보 후 재평가"
    if fail_to_pass >= th["pass_high"]:
        return "접촉/일시 노이즈 후보 (재현성 낮음)", "동일 샘플 반복 측정·다른 Socket/Tester 교차"
    if fail_to_fail >= th["fail_high"]:
        return "제품/조건/공정성 후보 (재현성 높음)", "온도·전압 분리 retest·Center/Edge 비교"
    return "혼재 가능 — 추가 분리 필요", "조건 분리 후 재검사로 신호 분해"


def _rates(frame, key, min_n, th):
    g = frame.groupby(key)["retest_result"]
    out = g.agg(retested="size", pass_n=lambda s: int((s == "Pass").sum())).reset_index()
    out["fail_to_pass"] = (out["pass_n"] / out["retested"] * 100).round(1)
    out["fail_to_fail"] = (100 - out["fail_to_pass"]).round(1)
    out["low_sample"] = out["retested"] < min_n
    cand = out.apply(lambda r: _interpret(r["fail_to_pass"], r["fail_to_fail"], r["low_sample"], th), axis=1)
    out["원인 후보"] = [c[0] for c in cand]
    out["다음 검증"] = [c[1] for c in cand]
    return out.drop(columns="pass_n").rename(columns={key: "group"})


def transition(df, min_n=None):
    """{표시명: DataFrame(group, retested, fail_to_pass, fail_to_fail, low_sample, 원인 후보, 다음 검증)}.
    재검사된 Fail(retest_result∈{Pass,Fail})만 대상. 비어 있으면 빈 dict."""
    th = cfg("thresholds")
    min_n = min_n or th["min_sample"]
    rt = df[df["is_fail"] & df["retest_result"].isin(["Pass", "Fail"])].copy()
    if rt.empty:
        return {}
    rt["__all__"] = "전체"
    out = {}
    for col, label in DIMS:
        if col not in rt.columns:
            continue
        out[label] = _rates(rt, col, min_n, th["retest"]).sort_values(
            "fail_to_pass", ascending=False).reset_index(drop=True)
    return out
