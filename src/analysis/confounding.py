"""Confounding Check (advanced_plan §D). 한 조건이 진짜 신호인지, 다른 변수에 끌려 올라간 것인지
직접표준화(direct standardization)로 점검한다. 원인 단정 대신 '교란 변수 배제 시도'. 정제 df(SSOT).

방법: 의심 변수 A의 최상위 그룹 a* 의 단순 lift(=fail_rate(a*)/평균)와,
교란 변수 B의 각 층에서 a* 의 상대위험을 a* 분포로 가중한 '보정 lift'를 비교한다.
보정 lift가 유지되면 단독 신호, 1 근처로 무너지면 B로 설명되는 혼재."""
import pandas as pd

from src.common.config_loader import load as cfg
from src.common.safe_math import safe_div

# (의심 변수 A, 교란 변수 B): A의 최상위 그룹이 B로 설명되는지 본다.
PAIRS = [("lot_id", "zone"), ("tester_id", "lot_id"), ("zone", "lot_id")]
LAB = {"lot_id": "생산묶음", "zone": "원판위치", "tester_id": "장비"}


def _verdict(crude, adj, th):
    if adj >= crude * th["keep"] and adj >= th["independent"]:
        return "단독 신호 가능", "교란 통제 후에도 신호 유지 → 이 변수 단독 검증 우선"
    if adj <= th["collapsed"]:
        return "혼재 — 교란변수로 설명 가능", "교란변수를 층화 통제하고 재평가 → 교란변수가 실제 동인일 수 있음"
    return "추가 분리 필요", "두 변수를 분리한 설계로 추가 데이터 확보 후 재평가"


def _row(df, A, B, avg, min_n, th):
    if avg <= 0:                                 # 불량 0 → 교란을 따질 신호 자체가 없음
        return None
    g = df.groupby(A)["is_fail"].agg(n="size", fails="sum")
    g = g[g["n"] >= min_n]
    if g.empty:
        return None
    fr = g["fails"] / g["n"] * 100
    a = fr.idxmax()
    crude = round(safe_div(fr[a], avg), 2)
    if crude <= 1:                               # 평균 대비 상승하지 않음 → 의심 신호 아님(점검 제외)
        return None
    sub = df[df[A] == a]
    num = den = 0.0
    for b, s in sub.groupby(B):
        strat_rate = df.loc[df[B] == b, "is_fail"].mean()
        num += len(s) * safe_div(s["is_fail"].mean(), strat_rate)
        den += len(s)
    adj = round(safe_div(num, den), 2)
    verdict, nxt = _verdict(crude, adj, th)
    return {"의심 신호": f"{LAB.get(A, A)}={a}", "교란 변수": LAB.get(B, B),
            "단순 lift": crude, "보정 lift": adj, "판정": verdict, "다음 검증": nxt}


def confounding(df, res):
    """DataFrame(의심 신호·교란 변수·단순 lift·보정 lift·판정·다음 검증). 컬럼 없으면 빈 표."""
    th = cfg("thresholds")
    cth, min_n = th["confounding"], th["min_sample"]
    rows = [r for A, B in PAIRS if {A, B} <= set(df.columns)
            for r in [_row(df, A, B, res.fail_rate, min_n, cth)] if r]
    return pd.DataFrame(rows, columns=["의심 신호", "교란 변수", "단순 lift", "보정 lift", "판정", "다음 검증"])
