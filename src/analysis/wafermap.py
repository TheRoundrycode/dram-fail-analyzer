"""Wafer Map & 공간 패턴 분석 (advanced_plan §A). 불량이 원판의 어느 위치에 몰리는지 2D로 본다.
원인은 '위치 의존성 후보'까지만 — 공정 Recipe 단정 금지. 정제 df(SSOT) + 분석 결과 res(zone 재사용)."""
import pandas as pd

from src.common.config_loader import load as cfg
from src.common.safe_math import safe_div


def _grid(df, g):
    """die_x/die_y 를 g×g 격자로 비닝한 셀별 불량률(히트맵용)."""
    d = pd.DataFrame({
        "x": pd.cut(df["die_x"], g, labels=False),
        "y": pd.cut(df["die_y"], g, labels=False),
        "is_fail": df["is_fail"].values})
    a = d.groupby(["x", "y"])["is_fail"].agg(n="size", fails="sum").reset_index()
    a["fail_rate"] = (a["fails"] / a["n"] * 100).round(1)
    return a


def _profile(df, col):
    """좌표축(die_x 또는 die_y)별 불량률 프로파일(라인 패턴 탐지용)."""
    p = df.groupby(col)["is_fail"].agg(n="size", fails="sum").reset_index()
    p["fail_rate"] = (p["fails"] / p["n"] * 100).round(1)
    return p


def _candidates(df, res, grid, xp, yp, w):
    """공간 패턴 → 원인 후보·근거·다음 검증 (구조 준수, 위치 의존성까지만)."""
    avg, rows = res.fail_rate, []
    z = res.by_var.get("zone")
    if z is not None and not z.empty:
        s = z.set_index("zone")["fail_rate"]
        edge, center = float(s.get("Edge", 0.0)), float(s.get("Center", 0.0))
        sig = center > 0 and edge >= center * w["edge_ratio"]
        rows.append(["원판 가장자리 공정 편차 후보", "높음" if sig else "낮음",
                     f"Edge {edge}% vs Center {center}%",
                     "Center/Edge 동일 조건 비교 · wafer map 재확인"])

    def line(prof, col, axis):
        p = prof[prof["n"] >= w["min_cell"]]
        if p.empty:
            return
        top = p.loc[p["fail_rate"].idxmax()]
        lift = round(safe_div(top["fail_rate"], avg), 2)
        rows.append([f"{axis} 라인 핸들링/Probe/접촉 후보", "높음" if lift >= w["line_lift"] else "낮음",
                     f"{axis}={int(top[col])} 불량률 {top['fail_rate']}% (lift {lift})",
                     "좌표계·Probe card 점검 · 다른 장비 교차 측정"])
    line(xp, "die_x", "X"); line(yp, "die_y", "Y")

    gc = grid[grid["n"] >= w["min_cell"]]
    if not gc.empty:
        top = gc.loc[gc["fail_rate"].idxmax()]
        lift = round(safe_div(top["fail_rate"], avg), 2)
        rows.append(["국소 Cluster(특정 영역) 후보", "높음" if lift >= w["cluster_lift"] else "낮음",
                     f"셀({int(top['x'])},{int(top['y'])}) 불량률 {top['fail_rate']}% (lift {lift})",
                     "해당 영역 die 재검사 · 특정 wafer 한정 여부 확인"])
    return pd.DataFrame(rows, columns=["원인 후보", "신호", "근거", "다음 검증"])


def wafermap(df, res):
    """{grid, x_profile, y_profile, candidates}. die_x/die_y 없으면 None."""
    if not {"die_x", "die_y"} <= set(df.columns) or df.empty:
        return None
    w = cfg("thresholds")["wafer"]
    grid = _grid(df, w["grid_n"])
    xp, yp = _profile(df, "die_x"), _profile(df, "die_y")
    return {"grid": grid, "x_profile": xp, "y_profile": yp,
            "candidates": _candidates(df, res, grid, xp, yp, w)}
