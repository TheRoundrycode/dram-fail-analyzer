"""재발 감시 룰(config/rules.yaml 표 주도) + 조치(재검사) 전후 비교 (analysis.md §10).
정제 df(SSOT)와 분석 결과 res만 사용(재계산 금지)."""
import operator

import pandas as pd

from src.common.config_loader import load as cfg
from src.common.safe_math import rate, safe_div

OPS = {">=": operator.ge, ">": operator.gt, "<=": operator.le, "<": operator.lt}


def _col_max(by, key, col):
    g = by.get(key)
    return float(g[col].max()) if g is not None and not g.empty else 0.0


def _zone_rate(by, z):
    g = by.get("zone")
    if g is None or g.empty:
        return 0.0
    return float(g.set_index("zone")["fail_rate"].get(z, 0.0))


def _metrics(df, res):
    by = res.by_var
    run = mx = 0
    for d in res.trend["delta"].fillna(0).tolist():
        run = run + 1 if d > 0 else 0
        mx = max(mx, run)
    fails = df[df["is_fail"]]
    return {
        "lot_max_lift": _col_max(by, "lot_id", "lift"),
        "edge_vs_center": safe_div(_zone_rate(by, "Edge"), _zone_rate(by, "Center")),
        "retention_ratio": safe_div((fails["test_item"] == "Retention").sum(), res.n_fail),
        "tester_max_lift": _col_max(by, "tester_id", "lift"),
        "consecutive_up_days": mx,
    }


def recurrence(df, res):
    """발동된 재발 감시 경고 표(DataFrame). 미정의 op/metric은 안전하게 무시."""
    m = _metrics(df, res)
    out = []
    for r in cfg("rules")["recurrence"]:
        val, op = m.get(r["metric"]), OPS.get(r.get("op"))
        if val is not None and op and op(val, r["threshold"]):
            out.append({"룰": r["id"], "지표값": round(val, 2),
                        "기준": r["threshold"], "경고": r["message"]})
    return pd.DataFrame(out)


def action_effect(df, res):
    """재검사 조치 전후: 재검사로 Pass 전환된 Fail을 제외한 유효 불량률."""
    recovered = int((df["is_fail"] & (df["retest_result"] == "Pass")).sum())
    after_fail = res.n_fail - recovered
    return {"before_rate": res.fail_rate, "after_rate": round(rate(after_fail, res.n_total), 2),
            "recovered": recovered, "before_fail": res.n_fail, "after_fail": after_fail}
