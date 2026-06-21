"""원인 가설 H1~H7 점수화. 증거 변수 → 가중치(config/weights.yaml) →
가능성 점수·확신도·영향도·전체 점수. 원인은 '확정'이 아니라 '가능성'이다(절대원칙).
입력은 정제 df(SSOT)와 분석 결과 res만 사용(재로드·재계산 금지)."""
import numpy as np
import pandas as pd

from src.analysis.engine import fail_rate_by
from src.common.config_loader import load as cfg
from src.common.safe_math import safe_div

CONF = ["낮음", "중간", "높음"]


def _entropy(counts):
    """정규화 엔트로피 0..1. 한 코드 집중→0, 여러 코드 균등→1(노이즈 신호)."""
    p = np.asarray(counts, float)
    p = p[p > 0]
    if len(p) < 2:
        return 0.0
    p /= p.sum()
    return float(-(p * np.log(p)).sum() / np.log(len(p)))


def _lift_str(lift, cap):
    return max(0.0, min((lift - 1) / (cap - 1), 1.0)) if cap > 1 else 0.0


def evidence(df, res, cap):
    """{증거명: (strength 0..1, coverage 0..1)}. 가용한 증거만 채운다."""
    nf = res.n_fail or 0
    fails = df[df["is_fail"]]
    ev = {}

    def lift_ev(name, col, group=None):
        g = res.by_var.get(col)
        if g is None or g.empty:
            return
        row = g[g[col] == group] if group is not None else g.head(1)
        if row.empty:
            return
        ev[name] = (_lift_str(float(row["lift"].iloc[0]), cap),
                    safe_div(int(row["fails"].iloc[0]), nf))

    lift_ev("lot_lift", "lot_id")
    lift_ev("wafer_lift", "wafer_id")
    lift_ev("edge_lift", "zone", "Edge")
    lift_ev("tester_lift", "tester_id")

    # 복합(고온·저전압) lift — by_var에 없으므로 df에서 직접(여전히 SSOT df 기반)
    sub = df[(df["temperature"] == 85) & (df["voltage"] == 0.95)]
    if len(sub):
        lift = safe_div(sub["is_fail"].mean() * 100, res.fail_rate)
        ev["temp_voltage_lift"] = (_lift_str(lift, cap), safe_div(int(sub["is_fail"].sum()), nf))

    if nf:
        ev["retention_fail_ratio"] = (safe_div((fails["test_item"] == "Retention").sum(), nf),) * 2
        vc = fails.loc[fails["fail_code"] != "", "fail_code"].value_counts()
        ev["fail_code_diversity"] = (_entropy(vc.values),) * 2

    rt = fails[fails["retest_result"].isin(["Pass", "Fail"])]   # Fail 내부 재검사만(coverage≤1)
    if len(rt):
        cov = safe_div(len(rt), nf)
        ev["retest_pass_ratio"] = (safe_div((rt["retest_result"] == "Pass").sum(), len(rt)), cov)
        ev["retest_fail_ratio"] = (safe_div((rt["retest_result"] == "Fail").sum(), len(rt)), cov)

    # I/O·접점 증거(선택 컬럼 있을 때만) → H7 활성. fail_rate_by 재사용.
    for name, col in [("dq_line_lift", "dq_line"), ("socket_lift", "socket_id"),
                      ("channel_lift", "channel_id")]:
        if col in df.columns:
            g = fail_rate_by(df, col, res.fail_rate, 1)
            if not g.empty:
                r = g.iloc[0]
                ev[name] = (_lift_str(float(r["lift"]), cap), safe_div(int(r["fails"]), nf))
    return ev


def _eval(df, res):
    """점수화 공통 코어: evidence + 가설별 (관련증거 rel·총가중치 tw).
    score()와 trace()가 이 결과를 공유 → 계산 중복 0(SSOT)."""
    w = cfg("weights")
    m, sc, names = w["matrix"], w["scoring"], w["hypotheses"]
    ev = evidence(df, res, sc["lift_cap"])
    per_h = []
    for h, label in names.items():
        rel = {e: m[e][h] for e in m if h in m[e] and e in ev}
        if sum(rel.values()):
            per_h.append((h, label, rel))
    return ev, sc, per_h


def score(df, res):
    """가설 순위표(DataFrame): code·hypothesis·possibility·confidence·impact·total·basis."""
    ev, sc, per_h = _eval(df, res)
    rows = []
    for h, label, rel in per_h:
        tw = sum(rel.values())
        poss = 100 * sum(wt * ev[e][0] for e, wt in rel.items()) / tw
        impact = 100 * sum(wt * ev[e][1] for e, wt in rel.items()) / tw
        support = sum(1 for e, wt in rel.items() if wt >= 2 and ev[e][0] >= 0.3)
        conf = CONF[min(support, 2)]
        total = (sc["blend"]["possibility"] * poss + sc["blend"]["impact"] * impact) \
            * sc["conf_factor"][conf]
        basis = ", ".join(e for e in sorted(rel, key=lambda x: -rel[x] * ev[x][0])[:3])
        rows.append({"code": h, "hypothesis": label, "possibility": round(poss, 1),
                     "confidence": conf, "impact": round(impact, 1),
                     "total": round(total, 1), "basis": basis})
    out = pd.DataFrame(rows).sort_values("total", ascending=False).reset_index(drop=True)
    out.index += 1
    return out


TRACE_COLS = ["code", "hypothesis", "evidence", "strength", "coverage", "weight", "contribution"]


def _apportion(parts, target, nd=1):
    """parts를 nd자리로 반올림하되 합이 target과 정확히 일치(최대잔차법).
    표시용 정합성 — 특정 행 왜곡 없이 잔차를 소수부 큰 행에 분배."""
    q = 10 ** nd
    out = [np.floor(p * q) / q for p in parts]
    short = int(round((target - sum(out)) * q))
    order = sorted(range(len(parts)), key=lambda i: -((parts[i] * q) % 1.0))
    for i in order[:max(short, 0)]:
        out[i] += 1 / q
    return [round(x, nd) for x in out]


def trace(df, res):
    """Evidence Trace — 가설 점수의 '근거'를 행 단위로 펼친다(원인 확정 아님, 산출 근거 설명).
    contribution = 100·weight·strength/Σweight 의 분해. 합 = 그 가설 possibility(반올림 정합 보장)."""
    ev, _, per_h = _eval(df, res)
    elabel = cfg("labels").get("evidence", {})
    rows = []
    for h, label, rel in per_h:
        tw = sum(rel.values())
        items = sorted(rel.items(), key=lambda kv: -kv[1] * ev[kv[0]][0])
        raw = [100 * wt * ev[e][0] / tw for e, wt in items]
        contrib = _apportion(raw, round(sum(raw), 1))   # 합 = possibility(반올림)
        for (e, wt), c in zip(items, contrib):
            s, cov = ev[e]
            rows.append({"code": h, "hypothesis": label, "evidence": elabel.get(e, e),
                         "strength": round(s, 3), "coverage": round(cov, 3),
                         "weight": wt, "contribution": c})
    return pd.DataFrame(rows, columns=TRACE_COLS)
