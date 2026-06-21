# analysis.md — 핵심 분석 엔진

> 담당 모듈: `src/analysis/`  ·  관련 Phase: 1~3
> 불량률·추세·Lift·복합조건·Interaction·가설 점수화·해결가능성 분류는 이 문서를 먼저 읽는다.
> 구현 시 [optimization.md](optimization.md)의 "단일 함수로 통일" 규칙 준수. 임계값/가중치는 `config/`.

## 1. 전체 불량률 (Phase 1)
- 전체 불량률 = Fail 수 / 전체 테스트 수 × 100, 정상률 = 100 − 불량률.
- 분모 0 가드(`safe_div`). 출력: 전체 테스트 수, Fail 수, 불량률, 정상률.

## 2. 날짜별 추세 (Phase 1)
- `test_date`별 불량률 시계열. 급증 시점 탐지(전일 대비 상승, 임계 초과).
- 판단: "N일차부터 급증 → 그 날짜의 lot/조건/장비 변화 우선 확인."

## 3. 변수별 불량률 (Phase 1)
대상 변수: lot · wafer · zone · test_item · 온도·전압 · tester · retest_result · (I/O는 io.md).
- **단일 함수 `fail_rate_by(df, group_col)`** 로 전부 처리(변수별 복붙 금지).
- 출력: 그룹별 불량률 + Top10 정렬 + 표본 수(표본 부족 플래그).

## 4. Lift (Phase 2)
- Lift = 특정 조건 불량률 / 전체 평균 불량률. (예: Edge 12% / 평균 3% = 4.0배)
- 분모 0 가드. 표본 부족 조건은 Lift 신뢰 낮음으로 표시.

## 5. 복합 조건 분석 (Phase 3)
- 2~3개 변수 **조합**의 불량률 계산(예: Edge + 고온·저전압 + Retention).
- 단일 대비 조합에서 급증하면 **복합 원인 후보(H6)**.

## 6. Interaction Score (Phase 3)
- Interaction = 조합 Lift / 가장 높은 단일 Lift.
- 해석(임계값 `config/thresholds.yaml`): <1.2 단일 연장 / 1.2~1.5 약한 복합 / ≥1.5 복합 후보 / ≥2.0 강한 복합 후보.

## 7. 원인 가설 분류 H1~H7 (Phase 2) — 확정 아님, **가설**
| 코드 | 가설 | 쉬운 설명 |
|---|---|---|
| H1 | 제품 동작 마진 부족 가능성 | 특정 조건에서 안정적으로 못 버팀 |
| H2 | 원판 위치 의존성/공정 편차 | 특정 위치(Edge 등)에 집중 |
| H3 | 테스트 장비/접촉 문제 | 특정 장비·접촉에서 발생 |
| H4 | 테스트 기준값/프로그램 문제 | 기준 과엄격·조건 설정 문제 |
| H5 | 일시적 측정 노이즈 | 실제 불량 아닌 측정 오류 |
| H6 | 복합 원인 | 여러 조건 동시 작용 |
| H7 | I/O·핀·접점 이상 후보 | 특정 신호선·접점·채널 집중 → [io.md](io.md) |

## 8. 가설 점수화 (Phase 2) — 가능성 점수
증거 변수(lot_lift, wafer_lift, edge_lift, retention_fail_ratio, temp_voltage_lift, tester_lift,
retest_fail_ratio, retest_pass_ratio, fail_code_diversity, dq_line_lift, socket_lift, channel_lift)를
계산 → **가중치 매트릭스(`config/weights.yaml`, PDF §11)** 로 각 가설 점수 산출.
- 가중치는 표(높음/중간/낮음/없음)로 데이터화. 코드 분기 떡칠 금지(optimization.md §3).
- 출력: 가설별 가능성 점수 + 확신도 + 영향도 + 전체 점수 + 근거 요약. **순위표**로 제공.
- 점수는 "정답"이 아니라 **가능성**임을 UI/리포트에 명시.

**구현 메모 (Phase 2, `src/analysis/hypothesis.py`)**
- 증거 strength(0~1): lift류는 `(lift-1)/(lift_cap-1)` 클립, 비율류(retention·retest)는 비율 그대로,
  `fail_code_diversity`는 **정규화 엔트로피**(한 코드 집중→0 노이즈 신호 낮음, 흩어짐→1 높음).
- 가능성 = 가중 strength 정규화×100. 영향도 = 가중 coverage(해당 불량이 전체 Fail에서 차지하는 비중)×100.
- 확신도 = 강한 증거(가중치≥2 & strength≥0.3) 개수 → 낮음/중간/높음.
- 전체 점수 = (blend.possibility·가능성 + blend.impact·영향도) × 확신도계수. 모든 계수 `config/weights.yaml`.
- I/O 증거(dq/socket/channel)는 컬럼 있을 때만 기여 → Phase 4에서 H7 활성. 미가용 증거는 분모에서 제외.

**Evidence Trace (전문성 강화 A1, `hypothesis.trace`)**
- 목적: 점수가 블랙박스로 보이지 않게, 가설별 점수의 **산출 근거**를 행 단위로 펼친다. **원인 확정 아님.**
- 중복 금지: `score()`/`trace()`가 공통 코어 `_eval()`(evidence + 가설별 rel)을 공유 → 계산 재구현 0.
- 컬럼: code·hypothesis·evidence(표시명 `config/labels.yaml: evidence`)·strength·coverage·weight·contribution.
- `contribution = 100·weight·strength / Σweight` → 가설별 합 = 그 가설의 possibility(정확히 일치, 검증됨).
- 노출: Streamlit(가설 Ranking 하단)·API(`evidence_trace`)·React(가설 페이지)·리포트(Excel 시트·PDF 섹션).

## 9. 해결 가능성 분류 A~E (Phase 2)
| 분류 | 의미 | 예시 |
|---|---|---|
| A. PE 단독 조치 가능 | 테스트 조건·재검사 기준으로 조치 | Test Limit 비교, Retest Rule |
| B. PE 즉시 차단 가능 | 유출 방지 조치 | Lot Hold, Screening |
| C. 협업 필요 | 공정·소자·설계·장비팀 협업 | Edge 편차, 마진 부족 |
| D. 현재 판단 불가 | 데이터 부족 → 추가 검증 | 재검사·표본 부족 |
| E. PE 단독 근본 해결 불가 | 공정·설계 변경 필요 | Cell 특성, Recipe |

## 10. 조치 전략 4종 (Phase 2~3)
즉시 조치(유출 차단) / 추가 검증(가설 신뢰도↑) / 근본 조치(반복 원인 축소) / 재발 방지(자동 감지).
- **재발 감시 룰**은 `(지표, 비교, 임계, 메시지)` **룰 테이블**로 정의해 일괄 평가(optimization.md §3).
  예: lot 불량률 ≥ 평균×2, Edge ≥ Center×2, Retention 비중 ≥ 50%, tester ≥ 평균×2, 3일 연속 상승 등.
- 조치 전후 비교(Phase 3): 조치 적용 전/후 불량률 차이 자동 계산.

## 10-1. Retest Transition Matrix (강화 A2, `src/analysis/retest.py`)
- 재검사된 Fail(retest_result∈{Pass,Fail})만 대상. 차원별 Fail→Pass / Fail→Fail 전환율.
- 차원: 전체·tester_id·socket_id·fail_code·test_item. 각 행에 **원인 후보·다음 검증**(재현성 신호 해석).
- 해석 임계값 `config/thresholds.yaml: retest`(pass_high·fail_high). 표본 부족은 판단 보류.
- Retest를 정상 확정으로 쓰지 않는다 — 재현성 신호로만. 노출: Streamlit·API·React·Excel·PDF.

## 10-2. Confounding Check (강화 A4, `src/analysis/confounding.py`)
- 의심 변수 A의 최상위 그룹 a*의 **단순 lift** vs 교란 변수 B로 **직접표준화한 보정 lift** 비교.
- 보정 lift = Σ(층 b에서 a* 표본수 × [a* in b 불량률 / 전체 in b 불량률]) / Σ표본수.
- 유지→단독 신호, 1 근처로 무너짐→교란(B로 설명). 판정+다음 검증. 임계값 `config: confounding`.
- 원인 단정 대신 **교란 변수 배제 시도.** PAIRS·LAB은 코드 상단 테이블. 노출: 전 화면·리포트.

## 11. 표준 결과 객체
분석 결과는 통일된 스키마(dataclass/dict)로 반환 → UI·cost·ai·report가 동일 입력 사용
(`src/common/schema.py`). 개별 화면이 raw 계산을 다시 돌리지 않는다.
