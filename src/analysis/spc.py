"""SPC p-chart (advanced_plan §F). 날짜별 불량률이 정상 변동인지 이상 변동인지 구분한다.
관리한계(UCL/LCL)는 가상 데이터 통계 기준 — 실제 공정 관리 기준이 아니다. res.trend(SSOT) 재사용."""
import math

import pandas as pd

from src.common.config_loader import load as cfg


def control_chart(res):
    """{chart, signals, center}. p-chart 한계선 + 이상신호(이탈·연속상승). 데이터 없으면 None."""
    t = res.trend
    if t is None or t.empty:
        return None
    sp = cfg("thresholds").get("spc", {"sigma": 3, "run": 3})
    z, run = sp["sigma"], sp["run"]
    pbar = res.fail_rate / 100                       # 중심선(전체 비율)

    rows = []
    for _, r in t.iterrows():
        n, fr = int(r["n"]), float(r["fail_rate"])
        se = math.sqrt(pbar * (1 - pbar) / n) * 100 if n > 0 else 0.0
        ucl, lcl = round(pbar * 100 + z * se, 2), round(max(0.0, pbar * 100 - z * se), 2)
        rows.append({"test_date": str(r["test_date"]), "fail_rate": fr, "n": n,
                     "center": round(pbar * 100, 2), "ucl": ucl, "lcl": lcl,
                     "out": fr > ucl or fr < lcl})
    chart = pd.DataFrame(rows)

    flags, up = [False] * len(chart), 0           # N일 연속 상승 런 룰
    fr = chart["fail_rate"].tolist()
    for i in range(1, len(fr)):
        up = up + 1 if fr[i] > fr[i - 1] else 0
        if up >= run - 1:
            for j in range(i - run + 1, i + 1):
                flags[j] = True
    chart["run_up"] = flags

    sig = []
    if chart["out"].any():
        sig.append(["관리한계 이탈 (이상 변동 후보)", ", ".join(chart.loc[chart["out"], "test_date"]),
                    "해당 날짜의 lot/조건/장비 변경점 우선 확인"])
    if chart["run_up"].any():
        sig.append([f"{run}일 연속 상승 (특수 원인 후보)", ", ".join(chart.loc[chart["run_up"], "test_date"]),
                    "상승 시작 시점의 변경점 확인"])
    if not sig:
        sig.append(["정상 변동 범위 내", "관리한계 내", "정기 모니터링 유지"])
    signals = pd.DataFrame(sig, columns=["판정", "구간", "다음 검증"])
    return {"chart": chart, "signals": signals, "center": round(pbar * 100, 2)}
