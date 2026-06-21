# DRAM Fail Analyzer — 테스트 불량 원인 가설 분류 & 조치 추천 대시보드

가상 DRAM 테스트 데이터(CSV)를 입력하면 불량이 **언제·어디서·어떤 조건**에서 집중되는지 분석하고,
원인을 **확정이 아닌 가능성 점수**로 분류하여 해결 가능성·예상 비용 효과·후속 조치까지 제안하는
Python 분석 대시보드입니다. SK하이닉스 PE(Product Engineering) 직무 **포트폴리오** 목적.

> ⚠️ 실제 기업 데이터·원가가 아닌 **가상 데이터/가정값** 기반입니다. AI는 원인을 **확정하지 않으며**,
> 원인은 가능성 점수·확신도로만, 비용 효과는 추정치로만 제시합니다.

## 핵심 특징
- 전체/날짜별/변수별 불량률 분석 + 이상 급증 탐지
- **원인 가설(H1~H7) 점수화** — 증거 변수에 가중치를 적용한 가능성·확신도·영향도
- **해결 가능성 분류(A~E)** + 즉시/추가검증/근본/재발방지 조치 자동 생성
- **복합 조건·Interaction Score** — 단일이 아닌 조합 원인 탐지
- **재발 감시 룰**(설정 기반) + 재검사 조치 전후 비교
- **I/O·접점 이상 후보 탐지**(DQ라인·소켓·채널)
- **AI Insight** — 분석 요약을 사람이 읽는 문장으로(원인 비확정)
- **PDF / Excel 리포트** 다운로드

## 실행 방법 (2가지)

### A. 제품형 UI — React + FastAPI (권장, 레퍼런스급 화면)
백엔드(분석 엔진)와 프론트(SaaS 대시보드)를 각각 띄웁니다. **터미널 2개:**

```bash
# 터미널 1 — FastAPI 백엔드 (프로젝트 루트에서)
pip install -r api/requirements.txt
uvicorn api.main:app --reload --port 8000

# 터미널 2 — React 프론트
cd web
npm install
npm run dev        # http://localhost:5173 자동 열림
```
`web`은 `/api` 요청을 8000번 백엔드로 프록시합니다. 로그인 화면(아무 값 입력) → 대시보드.

### B. 분석 도구 — Streamlit (단일 실행, 빠름)
```bash
pip install -r requirements.txt
streamlit run app.py
```
화면에서 **"샘플 데이터로 분석"** 을 누르면 의도적 불량 패턴이 주입된 가상 데이터로 전체 기능을 시연합니다.
직접 만든 CSV는 업로드하여 분석할 수 있습니다(스키마: `docs/data.md`).

## 샘플 CSV 생성 (선택)
```bash
python -m src.data.sample   # data/sample/dram_sample.csv 생성
```

## 프로젝트 구조
```
app.py                Streamlit 진입점 (UI는 계산 결과만 렌더)
config/               가중치·임계값·비용·표시명·재발룰 (YAML, 하드코딩 분리)
src/
  data/               샘플 생성 · 검증·정제(SSOT 단일 진입점)
  analysis/           불량률·추세·Lift·가설점수화·해결분류·복합/Interaction·재발감시
  cost/               비용 효과 추정
  io_analysis/        I/O·접점 이상 후보
  ai/                 AI Insight (요약 JSON → 문장)
  report/             PDF(reportlab) · Excel(openpyxl)
  common/             config 로더·방어수학·검증·결과스키마·차트 (재사용 유틸)
docs/                 도메인별 유지보수 문서 (CLAUDE.md 라우팅)
```

## 설계 원칙
- **데이터 단일 출처(SSOT):** 로드·정제는 `src/data`에서만. 다른 모듈은 결과 객체만 사용.
- **로직/UI 분리:** 분석은 숫자만 반환, 화면·리포트는 그것을 그릴 뿐.
- **설정 외부화:** 가중치·임계값·비용은 `config/*.yaml`에서 조정(코드 수정 불필요).
- **짧은 코드·중복 제거:** 변수별 분석·I/O는 단일 함수(`fail_rate_by`)로 통일.
- **코드 리뷰 루프:** 1차 작성(Claude) → 정적 리뷰(Codex, `codexreview.md`→`answer.md`) → 판정·수정 기록(`fixed.md`).

## 한계
단일 테스트 데이터만으로 실제 Root Cause를 확정할 수 없습니다. 본 도구는 불량 집중 구간과 원인
**가능성**을 점수화해 검증 우선순위와 조치 방향을 제안하는 **의사결정 보조 도구**입니다.
