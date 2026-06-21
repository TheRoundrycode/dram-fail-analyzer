# ui.md — 화면 구성 · 디자인 시스템 · 차트

> 담당 모듈: `src/ui/`, `app.py`  ·  관련 Phase: 1~4
> **UI는 계산하지 않는다.** 분석/cost/io/ai 모듈의 결과 객체만 받아 그린다(optimization.md §4).
> 색상·폰트·표시명은 `config/theme.yaml`, `config/labels.yaml`로 토큰화.

## 1. 디자인 방향
B2B 엔지니어링 대시보드. 화이트 배경 + 네이비 사이드바 + 블루 포인트. 카드 기반, 과한 장식 없는 실무형 SaaS.
수치·그래프·표 명확. 비전공자용 쉬운 표시명.

## 2. 색상 팔레트 (핵심)
- Primary Blue `#2563EB` / Hover `#1D4ED8` / Light `#EFF6FF` / Border `#BFDBFE`
- Sidebar: BG `#071A2F`, Secondary `#0B2239`, Active `#2563EB`, Text `#F1F5F9`, Muted `#94A3B8`
- BG: App `#F8FAFC`, Card `#FFFFFF`, Table Header `#F1F5F9`
- Text: Main `#0F172A`, Secondary `#475569`, Muted `#94A3B8`
- Status: Success `#16A34A` / Warning `#F59E0B` / Danger `#DC2626` / Info `#0EA5E9` / Purple `#7C3AED`
- 해결분류 카드 Tint: A `#ECFDF5`/`#BBF7D0` · B `#FFFBEB`/`#FDE68A` · C `#EFF6FF`/`#BFDBFE` · D `#F8FAFC`/`#E2E8F0` · E `#FEF2F2`/`#FECACA`

## 3. 폰트 / 레이아웃
- Font: `"Pretendard","Inter","Noto Sans KR","Apple SD Gothic Neo",sans-serif`
- Page Title 24/700, Section 18/700, Card Title 14/600, KPI 28/700, Body 14/400, Table 13.
- Sidebar 220px(#071A2F) · Content max 1440px · Padding 24 · Card gap 16 · Card radius 12, border `#E2E8F0`, shadow `0 1px 3px rgba(15,23,42,.08)`.
- Button: BG `#2563EB`, hover `#1D4ED8`, radius 8, height 40, weight 600.

## 4. 화면 목록 (PDF §16)
1. **로그인** — 서비스명 "DRAM Fail Analyzer", 아이디/비번, 저장 체크박스. (포트폴리오 완성도용)
2. **대시보드** — KPI 카드(전체 테스트 수·불량률·이상 감지 구간·예상 손실) + 불량률 추이 + 불량 유형 분포.
3. **데이터 업로드** — 드래그앤드롭, 형식 안내, 샘플 CSV 다운로드, 분석 시작. 안내: "가상/익명 CSV만 사용."
4. **비용 가정값 입력** — [cost.md](cost.md) 입력 항목 + 적용/기본값 복원.
5. **변수별 불량률 분석** — 탭(생산묶음/원판/위치/항목/온도·전압/장비/재검사/**I/O·접점**) + Top10 Bar + 기준선 + 전일 대비 + 상세 테이블.
6. **원인 가설 Ranking** — 순위/가능성 점수/확신도/영향도/전체 점수/근거. ([analysis.md](analysis.md) §8)
7. **해결 가능성 분류** — A~E 카드(해당 원인 수/대표 조치/담당 범위/우선 확인). Tint 색상 §2.
8. **조치 전략** — 즉시/추가검증/근본/재발방지 + Python 자동화 가능 항목.
9. **예상 비용 효과** — 카드 + 현재 vs 조치 후 vs 절감 그래프 + 항목별 테이블 + 추정치 주의 문구.
10. **AI Insight** — [ai.md](ai.md) 출력. "AI는 원인 확정 안 함" 원칙 표시.
11. **보고서 다운로드** — 미리보기, 기간 선택, 포함 항목 체크, PDF/Excel 버튼. ([report.md](report.md))

## 5. 차트 기준 (Plotly)
흰 카드 위, 축선 연회색, 기준선 점선, 이상 빨강 계열, 정상 파랑/회색, 개선 초록.
- 색: 기본 Bar `#3B82F6`, 이상 `#EF4444`, 개선 `#22C55E`, 기준선 `#94A3B8`, 보조 `#CBD5E1`, Pie `#2563EB`/`#60A5FA`/`#F59E0B`/`#EF4444`.
- 주요 차트: 추이 Line, lot/wafer Bar, 위치 Donut/Bar, 항목 Donut, 가설 Table, 우선순위 Bar, 비용 Waterfall, 조치 전후 Bar, DQ/Socket/Channel Bar.
- 차트는 **공통 헬퍼**(`src/common/charts.py`)로 생성, 화면마다 plotly 코드 복붙 금지.
