"""비용 효과 추정 (cost.md §3). 실제 기업 원가 아님 — 사용자 입력 가정값 기반 추정치(절대원칙).
음수·결측·NaN/Inf 입력은 방어. 분석 결과(res)의 불량률·테스트 수를 재사용(재계산 금지)."""
import math

KEYS = ["unit_profit", "baseline_rate", "improve_ratio", "test_time_unit", "risk_unit",
        "inspection_cost", "lot_hold_cost", "extra_inspections", "risk_reduce_count",
        "test_time_delta_s"]
PCT = {"baseline_rate", "improve_ratio"}        # 0~100 범위 제한
SIGNED = {"test_time_delta_s"}                   # 음수 허용(시간 감소)


def cost_effect(res, inp):
    """inp: cost_defaults.yaml 키 + 사용자 조정값. 반환: 항목별 금액 + 현재/조치후 손실.
    문자열·공란·음수·퍼센트 초과 입력은 명확한 ValueError로 방어(cost.md §4)."""
    inp = dict(inp)
    for k in KEYS:
        try:
            v = float(inp[k])
        except (TypeError, ValueError, KeyError):
            raise ValueError(f"비용 입력 '{k}'는 숫자여야 합니다.")
        if not math.isfinite(v):
            raise ValueError(f"비용 입력 '{k}'는 유한한 숫자여야 합니다.")
        if k not in SIGNED and v < 0:
            raise ValueError(f"비용 입력 '{k}'는 0 이상이어야 합니다.")
        if k in PCT and not 0 <= v <= 100:
            raise ValueError(f"비용 입력 '{k}'는 0~100(%) 범위여야 합니다.")
        inp[k] = v

    n = res.n_total
    excess = max(0.0, (res.fail_rate - inp["baseline_rate"]) / 100 * n)   # 초과 Fail 수
    recover = excess * inp["improve_ratio"] / 100                         # 회수 가능 수량
    yield_saving = recover * inp["unit_profit"]
    screening = inp["extra_inspections"] * inp["inspection_cost"]
    test_time = inp["test_time_delta_s"] * inp["test_time_unit"]
    risk_cut = inp["risk_reduce_count"] * inp["risk_unit"]
    total = yield_saving + risk_cut - screening - inp["lot_hold_cost"] - test_time

    current_loss = excess * inp["unit_profit"]
    after_loss = (excess - recover) * inp["unit_profit"] + screening + inp["lot_hold_cost"] + test_time
    return {k: round(v) for k, v in dict(
        excess_fail=excess, recover=recover, yield_saving=yield_saving,
        screening=screening, test_time=test_time, risk_cut=risk_cut,
        current_loss=current_loss, after_loss=after_loss, total=total).items()}
