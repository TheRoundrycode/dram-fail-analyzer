"""분석 결과 표준 객체. 모듈 간(UI·cost·ai·report) 단일 전달 형식."""
from dataclasses import dataclass, field

import pandas as pd


@dataclass
class AnalysisResult:
    n_total: int                 # 전체 테스트 수
    n_fail: int                  # Fail 수
    fail_rate: float             # 불량률 %
    pass_rate: float             # 정상률 %
    trend: pd.DataFrame          # test_date, n, fails, fail_rate, delta, spike
    by_var: dict                 # {컬럼: DataFrame(group, n, fails, fail_rate, lift, low_sample)}
    warnings: list = field(default_factory=list)
