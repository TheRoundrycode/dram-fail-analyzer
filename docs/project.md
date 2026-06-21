# project.md — 개발 로드맵 & 진행 기록

> 목적: **컨텍스트 로스 방지.** 매 작업 시작 시 이 파일에서 "지금 어느 Phase, 다음 할 일"을 확인한다.
> 작업이 끝나면 아래 **진행 현황**의 체크박스와 **작업 로그**를 갱신한다.

---

## 0. 현재 상태 (항상 최신으로 유지)
- **현재 Phase:** ✅ 계획 전체 완성 — MVP(1~4) + 풀스택(React/FastAPI) + 강화 A1~A7 + PDF 단기안. Codex Round 1~23 전부 양측 OK.
- **다음 할 일:** (선택) PDF 차트 이미지 삽입 · HTML PDF 전환(장기안) · 배포(Streamlit Cloud/Vercel+Render) · pytest 스모크 테스트
- **마지막 갱신:** 2026-06-18
- **리뷰 모드:** 매 라운드 외부 Codex(다른 모델 교차검증) 유지. 좌 Claude / 우 Codex 데스크톱 앱.

---

## 1. 개발 철학
- Claude에게 한 번에 전체를 만들라고 하지 않는다. **모듈 단위로 나누어** 요청한다.
- 각 모듈은 독립적으로 테스트 가능해야 한다.
- 매 단계 완료 시 동작 확인 → 문서 갱신 → 다음 단계.

## 2. 모듈 개발 순서 (PDF §22 기준)
1. 프로젝트 폴더 구조 설계 → 2. 샘플 CSV 생성기 → 3. 데이터 검증 모듈 →
4. 불량률 계산 → 5. 날짜별 추세 → 6. 변수별 분석 → 7. 복합 조건 분석 →
8. 원인 가설 점수화 → 9. 해결 가능성 분류 → 10. 비용 효과 계산 →
11. I/O·접점 분석 → 12. Streamlit 화면 → 13. AI Insight → 14. PDF/Excel 리포트 → 15. README

---

## 3. Phase별 범위 & 완료 기준 (DoD)

### Phase 0 — 문서 구조화  ✅ 완료
- [x] CLAUDE.md (라우터)
- [x] docs/ 도메인 문서 일괄 작성
- [x] config/ 골격 YAML (thresholds, labels)

### Phase 1 — 데이터 & 기초 분석 (MVP 1단계)  ⬅ 현재 (코드 1차 완료)
관련 문서: [data.md](data.md), [analysis.md](analysis.md)
- [x] 폴더 구조/`app.py` 골격
- [x] 샘플 CSV 생성기 (의도적 불량 패턴 주입: LOT_C·Edge·복합·T3·후반추세)
- [x] CSV 검증 모듈 (컬럼 누락·빈값·날짜형식·pass_fail 값) — `src/data/loader.py` SSOT
- [x] 전체 불량률/정상률 계산
- [x] 날짜별 추세 분석 (급증 spike 플래그)
- [x] 변수별 불량률 분석 + 기본 그래프 (`fail_rate_by` 단일 함수)
- **DoD:** 샘플 CSV 업로드 → 불량률/추세/변수별 그래프 표시. ✅ (샌드박스 파이프라인 검증 완료)
- **메모:** retest_result는 pass_fail 후행값이라 단순 불량률 그룹화 부적합 → Phase 2 재검사 전용 지표로 이동.

### Phase 2 — 가설·조치·비용 (MVP 2단계)  ⬅ 현재 (코드 1차 완료, Codex 리뷰 대기)
관련 문서: [analysis.md](analysis.md), [cost.md](cost.md)
- [x] Lift 계산 (fail_rate_by에 통합)
- [x] 원인 가설(H1~H7) 점수화 (가중치 `config/weights.yaml`) — `hypothesis.py`
- [x] 해결 가능성 분류 (A~E) — `classify.py` (`config/actions.yaml`)
- [x] 조치 전략 자동 생성 (즉시/추가검증/근본/재발방지) — actions.yaml 표 주도
- [x] 원가 입력 기능 + 예상 비용 효과 계산 — `cost/model.py` (`config/cost_defaults.yaml`)
- **DoD:** 가설 Ranking·해결가능성/조치·비용 효과가 화면에 표시. ✅ (샌드박스 검증, seed 안정성 확인)
- **메모:** 데모 일관성 위해 샘플을 원인기반(fail_code·재검사 지속성)으로 보강. 다원인 점수 공존은 철학상 정상.

### Phase 3 — 복합 분석 & 감시 (MVP 3단계)  ⬅ 현재 (코드 1차 완료)
관련 문서: [analysis.md](analysis.md)
- [x] 복합 조건(2~3변수 조합) 분석 — `interaction.py`
- [x] Interaction Score 계산 (임계값 thresholds.yaml)
- [x] 조치 전후 비교 — `monitor.action_effect` (재검사 회복 반영)
- [x] 재발 감시 룰 생성 — `monitor.recurrence` (`config/rules.yaml` 표 주도)
- **DoD:** 조합 불량 급증 탐지 + 재발 경고 룰 출력. ✅ (복합 lift 3.19/Interaction 1.76, Edge 재발룰 발동, seed 안정)

### Phase 4 — 확장 & 산출물 (MVP 4단계)  ⬅ 현재 (4a 완료, 4b 진행 예정)
관련 문서: [io.md](io.md), [ai.md](ai.md), [report.md](report.md)
- [x] I/O·핀·접점 이상 후보 탐지 — `io_analysis/io.py` (H7 연동, fail_rate_by 재사용)
- [x] AI Insight Assistant (요약 JSON → 문장) — `ai/insight.py` (규칙기반 fallback, 원본 미전달)
- [x] PDF 리포트 다운로드 — `report/pdf.py` (reportlab, CID 한글 폰트)
- [x] Excel 리포트 다운로드 — `report/excel.py` (openpyxl, 10시트)
- [x] 포트폴리오용 README — `README.md`
- **DoD:** 분석 전체가 PDF/Excel로 출력되고 README만 보고 실행 가능. ✅ (PDF 한글 렌더 검증, Excel 10시트, with_io 유무 모두 동작)

---

## 4. 확장형 구조 (포트폴리오 이후, 선택)
Frontend `React/Next.js` · Backend `FastAPI` · DB `SQLite→PostgreSQL` ·
Auth `Supabase` · Deploy `Vercel + Render/Railway`.
→ MVP 완성 전까지는 **Streamlit 고정.** 조기 전환 금지.

---

## 5. 작업 로그 (최신이 위로)
> 형식: `YYYY-MM-DD | Phase | 한 일 | 남은 것/메모`

- 2026-06-18 | 강화 A7 | Next Verification Planner(planner.py) — 가설별 다음 검증 자동생성. 전 화면·리포트. **무인 리뷰어 도입**(내부 독립 서브에이전트) → Round21 승인 종결 | PDF 개선 남음
- 2026-06-18 | 강화 A6 | SPC p-chart(spc.py) — UCL/LCL·연속상승 룰. Streamlit·API·React(대시보드)·Excel·PDF. Day5 이탈 탐지. Codex R20 승인 종결 | A7 착수
- 2026-06-18 | 강화 A5 | 통계 신뢰도(confidence.py) — Wilson CI + 표본부족 판단보류. Streamlit·API·React(변수 페이지)·Excel·PDF. Codex R19 승인 종결 | A6 착수
- 2026-06-18 | 강화 A4 | Confounding Check(confounding.py) — 직접표준화 보정 lift로 교란 배제. Streamlit·API·React(가설 페이지)·Excel·PDF. Codex R17~18 1건 수용 종결 | A5 착수
- 2026-06-18 | 강화 A3 | Wafer Map(wafermap.py) — die_x/die_y 히트맵 + 가장자리/라인/cluster 후보. Streamlit(Plotly)·API·React(신규 페이지·CSS히트맵)·Excel·PDF. Codex R16 승인 종결 | A4 착수
- 2026-06-18 | 별도 | claude-project-kit 범용 거버넌스 틀 + .skill 패키지 제작(템플릿: CLAUDE/project/optimization/wiki/도메인/리뷰루프) | 재사용 자산
- 2026-06-18 | 강화 A2 | Retest Transition Matrix(retest.py) 구현 — 차원별 Fail→Pass/Fail. Streamlit·API·React(신규 페이지)·Excel·PDF. Codex R15 승인 종결 | A3 착수
- 2026-06-18 | 강화 A1 | Evidence Trace 구현(hypothesis.trace, _eval 코어 공유로 중복0). Streamlit·API·React·Excel·PDF 노출. Codex R13~14 2건 수용(1건 방식거부) → 종결 | A2 착수
- 2026-06-18 | 확장형 | Codex Round10~12 풀스택 리뷰 4건(P1 리포트 SSOT·P2 직렬화·P2 업로드/파싱 한글화) 수용·수정 → R12 승인, 풀스택 프론트 종결 | 본인 맥 실행 → 스크린샷 미세조정
- 2026-06-18 | 확장형 | React(Vite)+Tailwind 프론트 + FastAPI 백엔드 신설(api/, web/). 기존 엔진을 JSON API로 노출(재구현 0). 9화면·count-up·차트 애니메이션. 빌드 성공·API 검증 | Codex 리뷰
- 2026-06-18 | Phase 4b | PDF(reportlab CID한글)·Excel(openpyxl) 리포트 + README. 한글 폰트 이슈 해결(wiki #3) | Codex Round9 대기 → MVP 종결
- 2026-06-18 | Phase 4a | I/O 탐지·H7 연동·AI Insight 1차 구현 → Codex R8 승인, 4a 종결 | Phase 4b 착수
- 2026-06-18 | Phase 3 | 복합조건·Interaction·조치전후·재발감시 1차 구현(interaction.py·monitor.py·rules.yaml). 검증 통과 | Codex Round6 대기
- 2026-06-18 | Phase 2 | Codex R3~R5 지적 4건(비용 입력·재검사 coverage) 수용·수정 → R5 승인, Phase 2 종결 | Phase 3 착수
- 2026-06-18 | Phase 1 | Codex Round1 리뷰 4건(P1 결측·P1 날짜정렬·P2 검증·P3 기준선) 전부 수용·수정·재검증. wiki #1,#2 기록 | Phase 2 착수
- 2026-06-18 | Phase 1 | 코드 1차 완료(config·common·data·analysis·app) + Codex 리뷰 체계(codexreview/answer/fixed) 구축. 샌드박스 검증 통과 | Codex Round1 리뷰 반영 후 Phase 2
- 2026-06-18 | Phase 0 | CLAUDE.md + docs 구조화 완료 | Phase 1 폴더구조부터 시작
