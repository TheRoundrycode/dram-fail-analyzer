"""가상 DRAM 테스트 CSV 생성기. 의도적 불량 패턴을 주입한다(분석기 시연용).
분석 로직과 분리(optimization.md §4). 재현 위해 seed 고정."""
from pathlib import Path

import numpy as np
import pandas as pd

ZONES = ["Center", "Middle", "Edge"]
ITEMS = ["Read", "Write", "Retention", "Leakage"]
TESTERS = ["T1", "T2", "T3"]
LOTS = ["LOT_A", "LOT_B", "LOT_C", "LOT_D"]
FAIL_CODES = ["F01", "F02", "F03"]


def generate(rows=12000, days=5, seed=42, with_io=True):
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2026-06-01")
    d = pd.DataFrame({
        "test_date": start + pd.to_timedelta(rng.integers(0, days, rows), unit="D"),
        "lot_id": rng.choice(LOTS, rows),
        "wafer_id": ["W%02d" % w for w in rng.integers(1, 25, rows)],
        "die_x": rng.integers(0, 30, rows),
        "die_y": rng.integers(0, 30, rows),
        "zone": rng.choice(ZONES, rows, p=[.5, .3, .2]),
        "test_item": rng.choice(ITEMS, rows),
        "temperature": rng.choice([25, 85], rows),
        "voltage": rng.choice([1.05, 0.95], rows),
        "tester_id": rng.choice(TESTERS, rows),
    })
    # 기저 불량률 ~2% 위에 의도적 패턴을 더한다(원인별 신호를 뚜렷하게).
    is_complex = (d.temperature == 85) & (d.voltage == 0.95) & (d.test_item == "Retention")
    is_edge = d.zone == "Edge"
    is_lotc = d.lot_id == "LOT_C"
    p = np.full(rows, 0.02)
    p += is_lotc * 0.05                                                 # 특정 lot 급증(공정)
    p += is_edge * 0.10                                                 # Edge 집중(위치)
    p += is_complex * 0.20                                              # 복합 원인(마진)
    p += (d.tester_id == "T3") * 0.03                                   # 특정 장비
    p += (d.test_date.dt.day >= start.day + days - 2) * 0.03            # 후반 추세 상승

    is_io = pd.Series(False, index=d.index)
    if with_io:
        _add_io(d, rng, rows)
        is_io = (d.dq_line == "DQ7") | (d.socket_id == "S02") | (d.channel_id == "CH04")
        p += is_io * 0.06                                              # 특정 I/O·접점 집중

    fail = rng.random(rows) < np.clip(p, 0, 0.95)

    # fail_code는 원인과 연관(우선순위: 복합>위치>노이즈). 노이즈만 코드가 흩어진다.
    cause = np.where(is_complex, "F02", np.where(is_edge | is_lotc, "F03",
                     rng.choice(FAIL_CODES, rows)))
    d["pass_fail"] = np.where(fail, "Fail", "Pass")
    d["fail_code"] = np.where(fail, cause, "")
    # 재검사: 실제 결함(복합·Edge·LOT_C)은 지속 Fail, 노이즈성은 Pass로 전환되기 쉽다.
    real_cause = is_complex | is_edge | is_lotc
    retested = fail & (rng.random(rows) < 0.5)
    flip_p = np.where(real_cause, 0.10, 0.60)
    d["retest_result"] = np.where(
        retested, np.where(rng.random(rows) < flip_p, "Pass", "Fail"), "None")
    d["test_time_ms"] = np.round(rng.normal(12, 2, rows), 1)
    d["action_applied"] = np.where(fail & (rng.random(rows) < 0.3), "Y", "N")
    d["action_type"] = np.where(
        d.action_applied == "Y",
        rng.choice(["Retest", "Screening", "Hold"], rows), "")
    if with_io:                                                        # 접촉 상태: I/O 신호 경로일수록 불량
        d["contact_result"] = np.where(
            is_io & fail, rng.choice(["Weak", "Fail"], rows),
            np.where(fail, rng.choice(["Normal", "Weak"], rows, p=[.8, .2]), "Normal"))
    return d.sort_values("test_date").reset_index(drop=True)


def _add_io(d, rng, rows):
    """I/O·핀·접점 선택 컬럼 추가(in-place). DQ7·S02·CH04에 불량 신호를 심는다."""
    d["io_group"] = rng.choice(["DQ_GROUP_1", "DQ_GROUP_2"], rows)
    d["dq_line"] = rng.choice([f"DQ{i}" for i in range(8)], rows)
    d["pin_id"] = ["P%03d" % p for p in rng.integers(1, 64, rows)]
    d["channel_id"] = rng.choice(["CH01", "CH02", "CH03", "CH04"], rows)
    d["socket_id"] = rng.choice(["S01", "S02", "S03"], rows)
    d["site_id"] = rng.choice(["SITE_1", "SITE_2", "SITE_3"], rows)
    d["bit_index"] = rng.integers(0, 8, rows)
    d["bank_id"] = rng.choice([f"BANK_{i}" for i in range(4)], rows)
    d["row_addr"] = ["R%04d" % r for r in rng.integers(0, 2048, rows)]
    d["col_addr"] = ["C%04d" % c for c in rng.integers(0, 1024, rows)]


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "data" / "sample" / "dram_sample.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    generate().to_csv(out, index=False)
    print("saved", out)
