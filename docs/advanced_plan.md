# advanced_plan.md — 전문성 강화 기능 기획

> 목적: MVP가 "그럴듯한 대시보드"에서 끝나지 않도록, PE 관점의 검증 논리를 강화한다.
> 원칙: 실제 Root Cause 확정 금지. 모든 결과는 **원인 후보·증거·추가 검증 질문**으로 표현한다.

## 1. 냉정한 현재 한계
- 현재 기능은 불량 집중 구간, 가설 점수, 조치/비용/리포트를 보여준다.
- 다만 전문성이 약해 보이는 이유는 **증거의 깊이**가 부족하기 때문이다.
- 특히 "왜 이 가설이 올라왔는지", "다른 원인을 어떻게 배제할지", "다음 검증은 무엇인지"가 더 필요하다.
- 회로/공정 지식 없이 물리 원인을 단정하면 오히려 감점이다. 통계·패턴·검증 설계로 전문성을 만든다.

## 2. 우선순위 기능

### A. Wafer Map & 공간 패턴 분석  ✅ 구현 완료 (2026-06-18, 우선순위 3)
- 구현: `src/analysis/wafermap.py wafermap()` — die_x/die_y g×g 격자 히트맵(grid) + X/Y 축 프로파일 + 후보 판정.
- 후보: 가장자리 편차(Edge vs Center)·X/Y 라인 핸들링/Probe·국소 Cluster. 각 행에 신호·근거·다음 검증. 임계값 `config/thresholds.yaml: wafer`.
- 노출: Streamlit(Plotly 히트맵)·API(`wafermap`)·React(Wafer Map 페이지·CSS그리드 히트맵·nav)·Excel·PDF. 위치 의존성 후보까지만(공정 단정 금지).
- 목적: 불량이 원판의 어느 위치에 몰리는지 2D로 표시.
- 볼 수 있는 원인 후보:
  - Edge 집중: 원판 가장자리 공정 편차 가능성.
  - 특정 X/Y 라인: 장비 핸들링, Probe/접촉, 좌표계 관련 이슈 가능성.
  - 국소 Cluster: 특정 Wafer 영역 이상 후보.
- 구현: `die_x`, `die_y`, `wafer_id`, `zone`, `is_fail` 기반 heatmap/scatter.
- 주의: 공정 Recipe 원인 단정 금지. "위치 의존성 후보"까지만 표현.

### B. Pareto & Fail Signature 분석
- 목적: fail_code, test_item, retest_result 조합을 Pareto로 보여준다.
- 볼 수 있는 원인 후보:
  - 단일 Fail Code 집중: 특정 테스트 항목/조건 민감 가능성.
  - Fail Code 분산 + Retest Pass 높음: 측정 노이즈/접촉 가능성.
  - Retention Fail 지속: 조건 민감/마진 부족 가능성.
- 구현: `fail_code × test_item × retest_result` Top N, 누적 비중 80% 라인.
- 효과: "가장 먼저 볼 불량 유형"을 명확히 한다.

### C. Retest Transition Matrix  ✅ 구현 완료 (2026-06-18, 우선순위 2)
- 구현: `src/analysis/retest.py transition()` — 재검사된 Fail만 대상, 차원(전체·장비·소켓·불량코드·테스트항목)별 Fail→Pass / Fail→Fail.
- 출력: group·retested·fail_to_pass·fail_to_fail·low_sample·**원인 후보·다음 검증**(구조 준수). 임계값 `config/thresholds.yaml: retest`.
- 노출: Streamlit·API(`retest_matrix`)·React(재검사 매트릭스 페이지·nav 추가)·Excel(재검사전환 시트)·PDF(불량코드 섹션).
- 원칙: Retest는 정상 확정이 아니라 재현성 신호로만. 데모: F01(노이즈코드) Fail→Pass 54% → 접촉/노이즈, F03 → 제품/조건.
- 목적: Fail → Pass / Fail → Fail 전환을 원인 후보별로 나눈다.
- 볼 수 있는 원인 후보:
  - Fail→Pass 높음: 접촉/일시 노이즈/측정 재현성 낮음.
  - Fail→Fail 높음: 제품/조건/공정성 문제 가능성.
  - 특정 Tester에서만 Fail→Pass 높음: 장비/Socket/Contact 후보.
- 구현: 전체, tester_id, socket_id, fail_code, test_item별 전환율.
- 주의: Retest는 "정상" 확정이 아니라 재현성 신호로만 사용.

### D. Confounding Check (조건 혼재 점검)  ✅ 구현 완료 (2026-06-18, 우선순위 4)
- 구현: `src/analysis/confounding.py confounding()` — 의심 변수 최상위 그룹의 단순 lift vs **직접표준화 보정 lift** 비교.
- PAIRS: (생산묶음×원판위치)·(장비×생산묶음)·(원판위치×생산묶음). 판정: 단독 신호 / 혼재(교란으로 설명) / 추가 분리 필요 + 다음 검증.
- 임계값 `config/thresholds.yaml: confounding`. 노출: Streamlit·API(`confounding`)·React(가설 페이지 하단)·Excel(교란점검)·PDF.
- 데모: Edge 단순=보정 lift 1.72 → 단독 신호(lot 통제해도 유지). 단정 대신 교란 배제를 시도하는 전문성.
- 목적: 한 조건이 진짜 원인처럼 보이는지, 다른 변수에 끌려 올라간 것인지 확인.
- 볼 수 있는 원인 후보:
  - LOT_C가 높아 보이지만 대부분 Edge라면 Lot 원인보다 Edge 의존성 가능성.
  - Tester T3가 높아 보이지만 특정 Lot만 많이 테스트했다면 장비 단정 금지.
- 구현: 상위 가설별로 관련 변수 분포를 비교. 예: `tester_id × lot_id`, `zone × lot_id`.
- 출력: "단독 신호 / 혼재 가능 / 추가 분리 검증 필요".
- 전문성 포인트: 원인 단정 대신 교란 변수 배제를 시도한다.

### E. Statistical Confidence & Minimum Sample  ✅ 구현 완료 (2026-06-18, 우선순위 5)
- 구현: `src/analysis/confidence.py` — `wilson(fails,n)` 이항비율 신뢰구간 + `reliability(res)` 변수별 최고그룹 CI·판정. res.by_var 재사용.
- 판정: 표본 부족(min_sample 미만) 판단 보류 / CI하한 > 평균 → 우선 검증 후보 / 그 외 경계. 노출: Streamlit·API(`confidence`)·React(변수 페이지)·Excel(통계신뢰도)·PDF.
- 데모: 불량률 20%·표본 5건 → CI (3.6~62.4%) 신뢰 낮음 vs 표본 3000건 → (10.9~13.2%). 과대해석 방지·해석 절제.
- 목적: 표본이 적은 그룹의 과대해석을 막는다.
- 볼 수 있는 원인 후보:
  - 불량률은 높지만 표본이 적으면 판단 보류.
  - 표본 충분 + Lift 높음이면 우선 검증 후보.
- 구현: Wilson interval 또는 간단한 신뢰구간, 표본 부족 badge.
- UI: "불량률 20%, 표본 5건 → 신뢰 낮음"처럼 표시.
- 효과: 포트폴리오에서 데이터 해석 절제력이 보인다.

### F. SPC / Control Chart  ✅ 구현 완료 (2026-06-18, 우선순위 6)
- 구현: `src/analysis/spc.py control_chart()` — p-chart 중심선(p̄)·UCL/LCL(±3σ, σ=√(p̄(1-p̄)/nᵢ))·N일 연속 상승 룰. res.trend 재사용.
- 신호: 관리한계 이탈·연속 상승 → 판정+다음 검증. 임계값 `config: spc`. 노출: Streamlit(Plotly)·API(`spc`)·React(대시보드 SPC 차트)·Excel·PDF.
- 데모: Day5 15.43%>UCL 14.34% 이탈 + 06-03~05 3일 연속 상승 탐지(단순 추세가 놓친 후반 상승을 SPC가 포착).
- 주의: 관리한계는 가상 데이터 통계 기준, 실제 공정 관리 기준 아님.
- 목적: 날짜별 불량률이 정상 변동인지 이상 변동인지 구분.
- 볼 수 있는 원인 후보:
  - 특정 날짜 이후 중심선 상승: 공정/장비/조건 변경 가능성.
  - 하루만 튐: 일시 이벤트/측정 이슈 가능성.
- 구현: p-chart 개념으로 평균선, UCL/LCL, 3일 연속 상승 룰.
- 주의: 관리한계는 가상 데이터 기반 통계 기준, 실제 공정 관리 기준 아님.

### G. Evidence Trace 패널  ✅ 구현 완료 (2026-06-18, 우선순위 1)
- 목적: 가설 점수의 근거를 한 화면에서 추적 가능하게 한다.
- 구현: `hypothesis.trace()` — `score()`와 공통 코어 `_eval()` 공유(중복 0). 컬럼 code/hypothesis/evidence/strength/coverage/weight/contribution.
- `contribution`은 possibility의 분해(가설별 합 = possibility, 검증됨). 상세 [analysis.md](analysis.md).
- 노출: Streamlit·API(`evidence_trace`)·React(가설 페이지)·Excel 시트·PDF 섹션. 문구는 "원인 확정 아님, 산출 근거 설명".

### H. Next Verification Planner  ✅ 구현 완료 (2026-06-18, 우선순위 7 — 강화 마지막)
- 구현: `src/analysis/planner.py plan()` — 상위 가설별 다음 검증 단계. `config/verification_plan.yaml` 표 주도(행 추가로 확장).
- 노출: Streamlit·API(`verify_plan`)·React(조치 페이지)·Excel(다음검증계획)·PDF. 원인 단정 아님 — 다음 실험 제시.
- 목적: 가설별 다음 실험/검증 질문을 자동 생성한다.
- 예:
  - Edge 후보: Center/Edge 동일 조건 비교, wafer map 확인.
  - Tester 후보: 다른 Tester 교차 측정, socket swap.
  - Margin 후보: 온도/전압 조건 분리 retest.
  - Noise 후보: 동일 샘플 반복 측정, retest pass 비율 확인.
- 구현: `config/verification_plan.yaml` 룰 테이블.
- 효과: PE 업무처럼 "다음 액션"이 명확해진다.

## 3. 추천 개발 순서
1. Evidence Trace 패널: 기존 점수화 로직을 설명 가능하게 만든다.
2. Retest Transition Matrix: 현재 데이터와 잘 맞고 전문성이 즉시 올라간다.
3. Wafer Map: 시각적으로 강하고 DRAM/반도체 느낌이 난다.
4. Confounding Check: 단정 회피와 검증 설계 역량을 보여준다.
5. Statistical Confidence: 과대해석 방지.
6. SPC / Control Chart: 날짜 추세 전문성 강화.
7. Next Verification Planner: 보고서/AI Insight와 연결.

## 4. PDF 리포트 개선 계획  (우선순위 5 — 별도 진행, 이번엔 계획만)

### 4.1 현재 문제 — 실제 빌드로 확인한 근본 원인 (2026-06-18)
- **셀 래핑 부재(가장 큼):** `_table()`이 셀을 `str(...)`로만 넣어 `Paragraph` 래핑이 없다 → 긴 한글 문장(조치/근거/판정)이
  컬럼 폭을 넘으면 잘리거나 표가 가로로 터진다. `maxrows` 자르기만 있고 폭 제어가 없다.
- **컬럼 폭 미지정:** `Table(data)`가 내용 기반 자동 폭이라 A4(폭 ~180mm)에서 컬럼이 많으면 빽빽해진다.
- **CID 폰트 글리프 공백:** `HYGothic-Medium`(Adobe-Korea1)에 `·,→,※` 등 일부 기호가 없어 `_san()`으로 치환 중 —
  근본이 아니라 우회. 새 기호가 생기면 또 깨질 수 있다([wiki.md](wiki.md) #3).
- **표 중심·그래프 부재:** 차트가 없어 산출물 느낌이 약하다(화면 대비 빈약).
- **페이지 구조 약함:** page break/header/footer/페이지 번호가 없어 길어지면 가독성↓.

### 4.2 단기안 (reportlab 유지, 빠름)  ✅ 1차 적용 (2026-06-18)
- 적용됨: `_table`이 셀을 `Paragraph`로 래핑 + `colWidths`(PAGE_W/n) 명시 → 긴 한글 줄바꿈, 표 안 터짐.
  꼬리말(머리말/페이지 번호) `onFirstPage/onLaterPages`. 꼬리말 텍스트도 `_san` 경유.
- 남은 단기 개선(선택): 섹션별 PageBreak, 요약/Top3 카드 박스, 차트 이미지 삽입.
- 셀을 `Paragraph(_san(text), cellStyle)`로 래핑하고 `Table(data, colWidths=[...])`로 폭 명시.
- PDF 전용 컬럼 축소(이미 일부 적용) + 한 줄에 안 들어갈 텍스트는 요약본 사용.
- `SimpleDocTemplate`에 `onPage`로 header/footer·페이지 번호, 섹션 사이 `PageBreak`.
- 요약/Top3 가설/경고를 표가 아닌 카드형 박스로(색 박스 + 큰 숫자).
- 한계: CSS 수준 레이아웃은 안 됨. 차트 삽입은 가능하나 손이 많이 감.

### 4.3 장기안 (HTML 기반 PDF로 전환, 권장 최종형)
- Jinja2 HTML 템플릿 + **WeasyPrint**(CSS paged-media) 또는 Playwright(headless print).
- 화면과 동일한 디자인 토큰(`docs/ui.md`) CSS 재사용 → 화면-리포트 일관성.
- 한글: 웹폰트(Pretendard/Noto Sans KR) `@font-face`로 임베드 → CID 글리프 공백·`_san` 우회 불필요.
- 차트: Recharts/Plotly를 PNG로 내보내 `<img>` 삽입(또는 서버에서 matplotlib 생성).
- 비용: 의존성↑(WeasyPrint는 cairo/pango 시스템 라이브러리, Playwright는 브라우저). 배포 환경 고려 필요.

### 4.4 권장 판단
- **지금:** Evidence Trace 등 분석 기능 우선. PDF는 단기안(셀 래핑·폭·페이지 구조)으로 가독성만 먼저 확보.
- **포트폴리오 최종본:** HTML 기반 PDF로 전환이 안정적·고품질. 단, 의존성/배포를 함께 결정한 뒤 착수.
- 전환 시 `src/report/pdf.py`는 인터페이스(`build_pdf(payload)→bytes`)를 유지해 호출부(api/app) 변경 0.

## 5. 하지 말아야 할 것
- 회로 고장, 셀 물리 결함, 공정 Recipe 문제를 단정하지 않는다.
- 실제 SK하이닉스 원가/수율/공정 조건처럼 보이는 숫자를 만들지 않는다.
- 복잡한 ML 모델을 먼저 넣지 않는다. 데이터가 가상이고 설명 가능성이 더 중요하다.
- 기능을 늘리기 전에 각 기능의 "원인 후보 / 증거 / 다음 검증" 구조를 먼저 만든다.
