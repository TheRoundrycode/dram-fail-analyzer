# fixed.md — 확정 수정 기록 (Codex 리뷰 반영)

> 리뷰 루프에서 **실제로 적용한 수정**만 누적 기록한다(컨텍스트 최소화).
> 거부 건은 여기 적지 않는다 → `codexreview.md` [Claude 판정]에 사유로 남긴다.
> 심각한 버그성 수정은 `docs/wiki.md`에도 1건 교차 기록.

| 날짜 | Round | 파일 | 수정 내용 | 출처 | 이유 |
|---|---|---|---|---|---|
| 2026-06-18 | R1 | src/data/loader.py | pass_fail 결측을 ALLOWED 검사로 차단(결측이 정상 Pass로 집계되던 버그) | Codex P1 | 결측 시 불량률 왜곡 → 차단 |
| 2026-06-18 | R1 | src/analysis/engine.py | trend()를 날짜순 정렬 후 delta·spike 계산 | Codex P1 | 업로드 CSV 순서 무관하게 추세 정확성 보장 |
| 2026-06-18 | R1 | src/data/loader.py | NUMERIC 수치 강제(to_numeric)+zone 화이트리스트 검증 추가(테이블 주도) | Codex P2 | data.md §4 기준 충족, 이상값 차단 |
| 2026-06-18 | R1 | src/common/charts.py | `if baseline:` → `if baseline is not None:` (기준선 0 유효) | Codex P3 | 0 기준선이 비활성화되던 문제 |
| 2026-06-18 | R3 | src/cost/model.py | 입력 float 변환 try + 문자열/공란 ValueError | Codex P2 | TypeError 대신 명확한 메시지(cost.md §4) |
| 2026-06-18 | R3 | src/cost/model.py | baseline_rate·improve_ratio 0~100 범위 검증 | Codex P2 | improve_ratio>100 시 after_loss 음수 방지 |
| 2026-06-18 | R3 | app.py | 비용 number_input에 min/max 바운드 추가 | Codex P2 | UI에서 범위 밖 입력 차단 |
| 2026-06-18 | R3 | src/analysis/hypothesis.py | 재검사 증거를 fails 부분집합으로 한정 | Codex P2 | coverage>1·H3/H4/H5 과대산출 방지 |
| 2026-06-18 | R4 | src/cost/model.py | `math.isfinite` 가드 추가(NaN/Inf 차단) | Codex P2 | Inf→OverflowError·NaN 전파로 앱 다운 방지 |
| 2026-06-18 | R6 | src/analysis/monitor.py | recurrence에 `OPS.get` 적용(미정의 op 안전 무시) | Codex P2 | rules.yaml op 오타 시 KeyError 앱 다운 방지 |
| 2026-06-18 | R6 | src/analysis/monitor.py | `_col_max`/`_zone_rate` 헬퍼로 by_var 키 부재 방어 | Codex P2 | by_var 키 없을 때 KeyError 방지 |
| 2026-06-18 | R10 | api/main.py + web(api.js·store·Report) | 리포트 다운로드를 업로드 파일 기준으로(POST /report) — 화면/리포트 수치 일치 | Codex P1 | 업로드 분석인데 샘플 리포트 받던 SSOT 불일치 |
| 2026-06-18 | R10 | api/main.py | `clean()` 재귀 직렬화(NaN/Inf/np/Timestamp 전부) + ai.summary 포함 전 payload 적용 | Codex P2 | Inf/중첩 dict 직렬화 우회 방지 |
| 2026-06-18 | R10 | api/main.py | 업로드 검증 실패를 `HTTPException(400, detail)`로 | Codex P2 | 프론트가 명확한 한글 메시지 표시 |
| 2026-06-18 | R11 | api/main.py | `_read`에서 pd.read_csv 파싱 실패를 별도 한글 메시지로 분리 | Codex P2 | 빈 파일·인코딩 오류 시 영어 detail 방지 |
| 2026-06-18 | R13 | src/analysis/hypothesis.py | `trace()` 고정 스키마(TRACE_COLS) 반환 | Codex P2 | 빈 데이터에서 소비자(app/pdf) KeyError 방지 |
| 2026-06-18 | R13 | src/analysis/hypothesis.py | contribution 합=possibility 보장(최대잔차법 `_apportion`) | Codex P2(방식 변경 수용) | 잔차 행 왜곡 대신 표준 기법으로 정합 |
| 2026-06-18 | R17 | src/analysis/confounding.py | avg≤0·crude≤1(비상승) 시 None 반환 | Codex P2 | 무불량·무상승 신호에 교란 판정 내지 않게 |
| 2026-06-18 | R22 | src/report/pdf.py | SimpleDocTemplate에 left/rightMargin 18mm 명시 | Codex P2 | PAGE_W(표폭)와 실제 프레임 폭 불일치 → 우측 overflow 방지 |
