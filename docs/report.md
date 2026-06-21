# report.md — PDF / Excel 리포트 출력

> 담당 모듈: `src/report/`  ·  관련 Phase: 4
> 분석/cost/io/ai 결과 객체를 받아 **포트폴리오 제출 가능한** 리포트로 출력. 자체 계산 금지(재사용).

## 1. 기술
- PDF: HTML → PDF (`WeasyPrint` 또는 `ReportLab`). 한글 폰트(Pretendard/Noto Sans KR) 등록 필수(wiki.md 함정).
- Excel: `openpyxl`. 시트별 표 + 요약.

## 2. PDF 리포트 목차 (고정, PDF §20)
1. 프로젝트 개요
2. 데이터 요약
3. 전체 불량 현황
4. 날짜별 불량률 추이
5. 변수별 불량률 분석
6. 복합 조건 분석
7. I/O·접점 분석
8. 원인 가설 Ranking
9. 해결 가능성 분류
10. 조치 전략 및 대처 방안
11. 원가 입력값 및 비용 효과
12. 재발 방지 룰
13. 한계 및 추가 검증 필요 사항

## 3. 다운로드 화면 (UI §11 연계)
미리보기 · 분석 기간 선택 · 포함 항목 체크박스 · PDF 버튼 · Excel 버튼.

## 4. 필수 명시 사항 (포트폴리오 신뢰성)
리포트 말미 §13에 고정 명시:
- 실제 기업 데이터가 아닌 **가상 데이터** 기반.
- AI는 원인을 **확정하지 않음**.
- 비용 효과는 사용자 입력 **가정값 기반 추정치**.
- 원인은 확정이 아니라 **가능성 점수·확신도**로 표현.
- 프로젝트 **한계와 추가 검증 필요 사항** 명시.

## 5. 구현 메모 (Phase 4b 반영)
- **단일 진입점:** `src/report/builder.collect(df, cost_inp)` 가 전체 분석을 한 번 실행해 payload 반환.
  Excel·PDF·화면이 동일 payload를 공유 → 수치 불일치 없음(SSOT). 계산은 각 모듈에 위임(재구현 금지).
- **Excel:** `src/report/excel.py` (openpyxl). 시트: 요약·날짜별추세·변수별·가설Ranking·해결분류·복합조건·IO후보·재발감시·비용효과·AI요약.
- **PDF:** `src/report/pdf.py` (reportlab). 한글은 내장 **CID 폰트 `HYGothic-Medium`**(파일 불필요).
  Noto CJK .ttc는 CFF라 reportlab 미지원 → 사용 금지([wiki.md](wiki.md) #3). 미지원 기호는 `_san()`로 치환.
  TTF(.ttf) 한글 폰트는 보조 폴백(AppleGothic/Malgun/Nanum).
- **차트 이미지:** 현재 표 중심. Plotly→이미지(kaleido) 삽입은 선택(미적용).
