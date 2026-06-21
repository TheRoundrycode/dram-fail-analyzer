"""방어 수학 유틸 (SSOT). 0 나눗셈 방지·비율 계산은 여기서만."""


def safe_div(numer, denom, default=0.0):
    return numer / denom if denom else default


def rate(part, whole, pct=True):
    r = safe_div(part, whole)
    return r * 100 if pct else r
