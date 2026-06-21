"""복합 조건 분석 + Interaction Score (analysis.md §5,§6).
조합 조건의 불량률이 단일 조건보다 얼마나 강하게 튀는지 → 복합 원인(H6) 후보 판단.
입력은 정제 df(SSOT)와 전체 불량률만 사용."""
import pandas as pd

from src.common.config_loader import load as cfg
from src.common.safe_math import rate, safe_div

# 시연용 핵심 단일 조건(표시명: 마스크). 행 추가로 확장 가능.
CONDS = {
    "Edge(가장자리)": lambda d: d["zone"] == "Edge",
    "고온·저전압": lambda d: (d["temperature"] == 85) & (d["voltage"] == 0.95),
    "Retention(유지)": lambda d: d["test_item"] == "Retention",
}


def _rate(df, mask):
    n = int(mask.sum())
    return (round(rate(df.loc[mask, "is_fail"].sum(), n), 2) if n else 0.0), n


def interaction(df, overall_rate):
    """반환: (단일 조건 표 DataFrame, 조합 결과 dict)."""
    singles = {}
    for name, f in CONDS.items():
        fr, n = _rate(df, f(df))
        singles[name] = {"불량률": fr, "표본": n, "lift": round(safe_div(fr, overall_rate), 2)}

    combo_mask = pd.Series(True, index=df.index)
    for f in CONDS.values():
        combo_mask &= f(df)
    cfr, cn = _rate(df, combo_mask)
    combo_lift = round(safe_div(cfr, overall_rate), 2)
    max_single = max((s["lift"] for s in singles.values()), default=0.0)
    iscore = round(safe_div(combo_lift, max_single), 2)

    th = cfg("thresholds")["interaction"]
    label = ("강한 복합 원인 후보" if iscore >= th["strong"] else
             "복합 원인 후보" if iscore >= th["complex"] else
             "약한 복합 패턴" if iscore >= th["weak"] else "단일 원인 연장 가능성")

    singles_df = pd.DataFrame(singles).T.reset_index().rename(columns={"index": "조건"})
    combo = {"불량률": cfr, "표본": cn, "lift": combo_lift,
             "interaction": iscore, "판정": label}
    return singles_df, combo
