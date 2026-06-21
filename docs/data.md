# data.md — 데이터 스키마 · 샘플 생성 · 검증

> 담당 모듈: `src/data/`  ·  관련 Phase: 1
> 데이터 관련 작업(샘플 CSV, 컬럼, 검증)은 이 문서를 먼저 읽는다.

## 1. 기본 CSV 필수 컬럼
| 컬럼명 | 의미 | 예시 |
|---|---|---|
| test_date | 테스트 날짜 | 2026-06-01 |
| lot_id | 생산 묶음 ID | LOT_C |
| wafer_id | 원판 ID | W12 |
| die_x | 칩 X 위치 | 14 |
| die_y | 칩 Y 위치 | 8 |
| zone | 원판 위치 | Center / Middle / Edge |
| test_item | 테스트 항목 | Read / Write / Retention / Leakage |
| temperature | 테스트 온도 | 25 / 85 |
| voltage | 테스트 전압 | 1.05 / 0.95 |
| tester_id | 테스트 장비 ID | T1 / T2 / T3 |
| pass_fail | 테스트 결과 | Pass / Fail |
| fail_code | 불량 유형 | F01 / F02 / F03 |
| retest_result | 재검사 결과 | Pass / Fail / None |
| test_time_ms | 테스트 소요 시간 | 12.5 |
| action_applied | 조치 적용 여부 | Y / N |
| action_type | 적용 조치 | Retest / Screening / Hold |

## 2. I/O·핀·접점 선택 컬럼 (MVP 확장, Phase 4)
io_group, dq_line(DQ7), pin_id(P032), channel_id(CH04), socket_id(S02), site_id(SITE_3),
contact_result(Normal/Weak/Fail), bit_index(7), bank_id(BANK_2), row_addr(R1024), col_addr(C128).
→ 분석 로직은 [io.md](io.md).

## 3. 샘플 CSV 생성기 (핵심)
목적: **분석기가 잡아낼 수 있도록 "의도적 불량 패턴"을 심은** 가상 데이터 생성.
- 기본 불량률 ≈ 3% 수준의 정상 베이스라인 생성.
- 그 위에 **시연용 패턴**을 주입(파라미터로 on/off):
  - 특정 lot(LOT_C) 불량률 급증
  - Edge zone 불량 집중
  - 고온(85)·저전압(0.95) + Retention 조합 불량 급증 (복합 원인 시연)
  - 특정 tester/socket/channel/dq_line 집중 (I/O 시연)
  - 특정 날짜부터 추세 상승
- 재현성 위해 **seed 고정.** 행 수·기간·패턴 강도는 인자로.
- 생성 로직과 분석 로직은 **반드시 분리**(optimization.md §4). 출력: `data/sample/*.csv`.

## 4. 데이터 검증 모듈 (업로드 직후)
순서대로 검사하고 실패 시 **명확한 메시지**:
1. 필수 컬럼 존재 → 누락 시 누락 컬럼명 나열 (`require_columns`).
2. 타입/값 범위: pass_fail∈{Pass,Fail}, zone 화이트리스트, 숫자 컬럼 수치화.
3. 빈 데이터/0행 처리.
4. 날짜 파싱: `pd.to_datetime`, 실패 행 리포트.
5. 표본 수 경고: 전체·조건별 최소 표본 미만이면 경고 플래그(분석에서 "판단 불가" 연결).
> 검증 통과 데이터만 분석 모듈로 넘긴다. 임계값은 `config/thresholds.yaml`.

## 5. 표시명 매핑 (비전공자용)
실제 용어 → 화면 표시명은 **테이블(config/labels.yaml)** 로 관리. 예: Lot→생산 묶음, Wafer→원판,
zone Edge→가장자리, Retention Fail→데이터 유지 불량, Yield→정상률/수율. (PDF §4 전체 반영)
