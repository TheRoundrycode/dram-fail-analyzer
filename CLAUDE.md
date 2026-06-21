# CLAUDE.md — DRAM Fail Analyzer

> 이 파일은 **라우터(목차)**다. 작업 도메인에 맞는 `docs/*.md`를 먼저 읽고 컨텍스트를 확보한 뒤 코딩한다.
> 100줄 이내 유지가 원칙. 상세 내용은 절대 여기에 쌓지 말고 해당 도메인 문서로 보낸다.

## 1. 프로젝트 한 줄 정의
가상 DRAM 테스트 데이터(CSV)를 입력받아 불량이 **언제·어디서·어떤 조건**에서 집중되는지 분석하고,
원인을 **확정이 아닌 가설로 점수화**하여 해결 가능성·비용 효과·후속 조치까지 제안하는 Python 분석 대시보드.
SK하이닉스 PE(Product Engineering) 직무 **포트폴리오**가 목적.

## 2. 절대 원칙 (어길 시 프로젝트 정체성 훼손)
- 실제 기업 데이터/원가/수율/공정 정보를 사용·추정하지 않는다. **가상 데이터 전용.**
- AI는 **원인 판정자가 아니다.** Python 계산 결과의 해설·문서화 보조만 한다.
- 원인은 **확정값이 아니라 가능성 점수 + 확신도**로만 표현한다.
- 비용 효과는 사용자 입력 가정값 기반 **추정치**임을 항상 명시한다.
- 모든 화면/리포트는 **비전공자도 이해 가능한 쉬운 표시명**을 쓴다.

## 3. 기술 스택 (MVP 기준)
Frontend `Streamlit` · Logic `Python` · Data `Pandas/NumPy` · Viz `Plotly`
Report `WeasyPrint/ReportLab(PDF)`, `openpyxl(Excel)` · AI `Claude API` · Config `YAML/JSON` · Data `CSV`
→ 확장형(React/FastAPI/DB)은 [docs/project.md](docs/project.md) 참조.

## 4. 작업별 문서 라우팅 ★중요★
**아래 표에서 작업 도메인을 찾아 해당 문서를 먼저 Read 한 뒤 작업한다.**

| 작업하려는 것 | 먼저 읽을 문서 |
|---|---|
| 진행 단계·Phase·개발 순서·무엇을 다음에 만들지 | [docs/project.md](docs/project.md) |
| CSV 컬럼/스키마, 샘플 데이터 생성, 데이터 검증 | [docs/data.md](docs/data.md) |
| 불량률·추세·Lift·복합조건·Interaction·가설 점수화·해결가능성 분류 | [docs/analysis.md](docs/analysis.md) |
| 원가 입력·비용 효과 계산식 | [docs/cost.md](docs/cost.md) |
| I/O·DQ라인·핀·소켓·채널·접점 이상 탐지 | [docs/io.md](docs/io.md) |
| 화면 구성·디자인 시스템·색상·폰트·차트 | [docs/ui.md](docs/ui.md) |
| AI Insight Assistant(입력 JSON·출력 형식·프롬프트) | [docs/ai.md](docs/ai.md) |
| PDF/Excel 리포트 출력 구조 | [docs/report.md](docs/report.md) |
| 전문성 강화 기능 기획·후속 고도화 | [docs/advanced_plan.md](docs/advanced_plan.md) |
| 코드 중복 방지·클래스/테이블화·config 분리 원칙 | [docs/optimization.md](docs/optimization.md) |
| **Codex 코드리뷰 요청/판정** (Codex가 읽고 answer.md에 답변) | [codexreview.md](codexreview.md) → [answer.md](answer.md) → [fixed.md](fixed.md) |
| **오류 발생 시 / 같은 오류 재발 시 (먼저 확인!)** | [docs/wiki.md](docs/wiki.md) |

## 5. 폴더 구조 (목표)
```
.
├── CLAUDE.md            # 이 파일 (라우터)
├── docs/                # 유지보수 문서 (위 라우팅 표)
├── config/             # 가중치·기준값·비용 기본값 (YAML)
├── src/
│   ├── data/           # 샘플생성·검증        ↔ docs/data.md
│   ├── analysis/       # 분석 엔진           ↔ docs/analysis.md
│   ├── cost/           # 비용 계산           ↔ docs/cost.md
│   ├── io_analysis/    # I/O·접점 분석       ↔ docs/io.md
│   ├── ai/             # AI Insight          ↔ docs/ai.md
│   ├── report/         # PDF/Excel           ↔ docs/report.md
│   └── ui/             # Streamlit 화면      ↔ docs/ui.md
├── data/sample/        # 생성된 가상 CSV
└── app.py              # Streamlit 진입점
```

## 6. 코딩 시 공통 규칙
- **코드는 짧을수록 가점.** 묶을 수 있는 건 전부 묶는다(클래스·함수·테이블·변수). 불필요한 코드 생성 금지.
- **코드 작성 전 중복 추론 의무:** 기존 코드와 역할이 비슷하면 중복 여부를 먼저 추론 → 중복 아니면만 신규 작성,
  중복이면 기존 클래스/함수 **재사용**(일부만 다르면 파라미터로 일반화). 상세 절차 [docs/optimization.md](docs/optimization.md) §0.
- **데이터는 단일 출처(SSOT):** 로드·정제는 `src/data/` 한 곳에서만. 다른 모듈은 정제된 결과 객체만 사용. 재계산 금지.
- 분석 로직과 UI 코드를 **반드시 분리**한다. UI는 계산 결과만 받아 그린다.
- 가중치·기준값·비용 기본값은 코드에 **하드코딩 금지** → `config/*.yaml`.
- 함수는 짧게, 한 함수 한 책임. 0 나눗셈·빈 데이터·컬럼 누락·표본 부족·음수 입력은 항상 방어 코드 + 명확한 메시지.
- 새 기능/모듈을 만들면 해당 `docs/*.md`를 **갱신**한다. 문서와 코드를 같이 움직인다.
- 오류를 해결하면 [docs/wiki.md](docs/wiki.md)에 **증상·원인·해결·재발방지**를 1건 기록한다.

## 7. 작업 루프 (매 작업 권장 순서)
1) `docs/project.md`에서 현재 Phase·다음 할 일 확인
2) 위 라우팅 표에서 도메인 문서 Read
3) 구현 → 4) 검증/방어코드 → 5) 도메인 문서·project.md 갱신 → 6) 오류 있었으면 wiki.md 기록
