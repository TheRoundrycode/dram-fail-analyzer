"""데이터 검증 유틸. 경계(로더)에서 1회 호출. 실패 시 명확한 한글 메시지."""


def require_columns(df, cols):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"필수 컬럼 누락: {missing}")


def require_not_empty(df):
    if df is None or len(df) == 0:
        raise ValueError("빈 데이터입니다. CSV에 분석할 행이 없습니다.")
