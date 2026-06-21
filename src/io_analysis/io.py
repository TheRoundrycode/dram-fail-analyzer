"""I/O·핀·접점 이상 후보 탐지 (io.md). 선택 컬럼이 있을 때만 동작.
'고장 확정'이 아니라 추가 검증 후보 제안. 기존 fail_rate_by(engine)를 재사용(중복 금지)."""
import pandas as pd

from src.analysis.engine import fail_rate_by
from src.common.config_loader import load as cfg
from src.common.safe_math import safe_div

IO_COLS = ["dq_line", "socket_id", "channel_id", "pin_id", "bank_id"]
SIG = ["낮음", "낮음", "중간", "높음"]


def has_io(df):
    return {"dq_line", "socket_id", "channel_id"} <= set(df.columns)


def io_tables(df, avg, min_n):
    return {c: fail_rate_by(df, c, avg, min_n) for c in IO_COLS if c in df.columns}


def _sig(conds):
    return SIG[min(sum(bool(c) for c in conds), 3)]


def candidates(df, res):
    """반환: (경로별 불량률 표 dict, 후보 판정 DataFrame). I/O 컬럼 없으면 (None, None)."""
    if not has_io(df):
        return None, None
    th = cfg("thresholds")
    hi, rp_hi = th["io"]["lift_high"], th["io"]["retest_pass_high"]
    t = io_tables(df, res.fail_rate, th["min_sample"])

    def top(c):
        if c not in t or t[c].empty:
            return 0.0, "-"
        r = t[c].iloc[0]
        return float(r["lift"]), r[c]

    dq_l, dq_g = top("dq_line")
    sk_l, sk_g = top("socket_id")
    ch_l, ch_g = top("channel_id")
    bk_l, bk_g = top("bank_id")

    fails = df[df["is_fail"]]
    rt = fails[fails["retest_result"].isin(["Pass", "Fail"])]
    pass_ratio = safe_div((rt["retest_result"] == "Pass").sum(), len(rt))

    rows = [
        {"후보": "접촉/장비 문제 가능성", "신호": _sig([sk_l >= hi, ch_l >= hi, pass_ratio >= rp_hi]),
         "근거": f"Socket {sk_g}(lift {sk_l}), Channel {ch_g}(lift {ch_l}), 재검사 Pass전환 {round(pass_ratio*100)}%",
         "권고": "다른 Tester/Socket 교차 측정"},
        {"후보": "특정 I/O 라인 문제 가능성", "신호": _sig([dq_l >= hi, pass_ratio < rp_hi]),
         "근거": f"DQ {dq_g}(lift {dq_l}), 재검사 후에도 Fail 지속 여부 확인",
         "권고": "다른 Tester 교차 측정·Retest 재현성 확인"},
        {"후보": "내부 메모리 Array 위치 문제 가능성", "신호": _sig([bk_l >= hi]),
         "근거": f"Bank {bk_g}(lift {bk_l})",
         "권고": "내부 메모리 특성·조건 민감도 추가 검증"},
    ]
    return t, pd.DataFrame(rows)
