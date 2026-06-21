"""데이터 단일 출처(SSOT): CSV 로드·검증·정제는 오직 여기서만 수행한다.
다른 모듈은 prepare()가 돌려준 정제 DataFrame만 사용한다(재계산·재로드 금지)."""
import pandas as pd

from src.common.validate import require_columns, require_not_empty

REQUIRED = ["test_date", "lot_id", "wafer_id", "die_x", "die_y", "zone",
            "test_item", "temperature", "voltage", "tester_id", "pass_fail",
            "fail_code", "retest_result", "test_time_ms", "action_applied",
            "action_type"]
NUMERIC = ["die_x", "die_y", "temperature", "voltage", "test_time_ms"]
ALLOWED = {"pass_fail": {"Pass", "Fail"}, "zone": {"Center", "Middle", "Edge"}}


def prepare(df):
    """검증 + 파생(is_fail) → 분석용 정제 DataFrame. 샘플·업로드 공통 진입점."""
    require_not_empty(df)
    require_columns(df, REQUIRED)
    df = df.copy()
    df["test_date"] = pd.to_datetime(df["test_date"], errors="coerce")
    if df["test_date"].isna().any():
        raise ValueError("날짜 형식 오류: test_date를 해석할 수 없는 행이 있습니다.")
    for c in NUMERIC:
        df[c] = pd.to_numeric(df[c], errors="coerce")
        if df[c].isna().any():
            raise ValueError(f"숫자 컬럼 '{c}'에 숫자가 아닌 값/결측이 있습니다.")
    for c, ok in ALLOWED.items():
        bad = set(df[c].dropna().unique()) - ok
        if bad or df[c].isna().any():
            raise ValueError(f"'{c}' 허용값({sorted(ok)}) 외/결측 값 존재: {sorted(bad)}")
    df["is_fail"] = df["pass_fail"].eq("Fail")
    return df


def load(src):
    """파일 경로 또는 업로드 파일객체 → 정제 DataFrame."""
    return prepare(pd.read_csv(src))
