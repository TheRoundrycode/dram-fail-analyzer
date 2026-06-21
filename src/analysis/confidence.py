"""통계 신뢰도 & 최소 표본 (advanced_plan §E). 표본 적은 그룹의 과대해석을 막는다.
Wilson 신뢰구간 + 신뢰 판정. res.by_var(SSOT) 재사용 — 불량률 재계산 없음."""
import math

import pandas as pd

from src.common.config_loader import load as cfg


def wilson(fails, n, z=1.96):
    """이항비율 Wilson 신뢰구간(%) 하한·상한. n=0 가드."""
    if n <= 0:
        return 0.0, 0.0
    p, z2, d = fails / n, z * z, 1 + z * z / n
    center = (p + z2 / (2 * n)) / d
    half = z * math.sqrt((p * (1 - p) + z2 / (4 * n)) / n) / d
    return round(max(0.0, center - half) * 100, 1), round(min(1.0, center + half) * 100, 1)


def reliability(res):
    """변수별 최고 그룹의 Wilson CI + 신뢰 판정 표. res.by_var 재사용."""
    th = cfg("thresholds")
    labels = cfg("labels")["columns"]
    min_n, avg = th["min_sample"], res.fail_rate
    rows = []
    for col, g in res.by_var.items():
        if g is None or g.empty:
            continue
        r = g.iloc[0]
        n, lo, hi = int(r["n"]), *wilson(int(r["fails"]), int(r["n"]))
        if n < min_n:
            v = "표본 부족 — 판단 보류"
        elif lo > avg:
            v = "신뢰 가능 — 우선 검증 후보"
        else:
            v = "경계 — 추가 표본 필요"
        rows.append({"변수": labels.get(col, col), "최고 그룹": str(r[col]), "표본": n,
                     "불량률": r["fail_rate"], "CI하한": lo, "CI상한": hi, "신뢰 판정": v})
    return pd.DataFrame(rows, columns=["변수", "최고 그룹", "표본", "불량률", "CI하한", "CI상한", "신뢰 판정"])
