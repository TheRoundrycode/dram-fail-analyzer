# wiki.md — 오류·해결 기록 (트러블슈팅 로그)

> **목적:** 컨텍스트가 압축/로스되어도 *이미 겪고 해결한 오류를 다시 헤매지 않게* 한다.
> **규칙:** 오류를 해결할 때마다 아래 형식으로 **1건 추가**. 같은 증상 재발 시 **먼저 이 파일을 검색**한다.
> 해결되지 않은 것은 "미해결"로 남겨 다음 시도가 중복되지 않게 한다.

---

## 사용법
1. 오류 발생 → 이 파일에서 키워드 검색(증상/에러메시지).
2. 있으면 → 기록된 해결책 적용. **이미 실패한 시도는 다시 하지 않는다.**
3. 없으면 → 해결 후 아래 템플릿으로 새 항목 추가.

## 기록 템플릿 (복사해서 사용)
```
### [번호] 짧은 증상 제목
- 날짜:
- 발생 위치(파일/모듈):
- 증상 / 에러메시지:
- 원인(파악된 것):
- 시도했으나 실패한 것: (재시도 방지용 — 반드시 기록)
- 최종 해결책:
- 재발 방지(코드/설정/문서 반영):
- 상태: 해결 / 미해결
```

---

## 자주 예상되는 함정 (선제 체크리스트)
> 아직 실제 오류는 아니지만, 이 프로젝트에서 터지기 쉬운 지점. 막히면 여기부터 본다.
- **0으로 나누기:** Lift/불량률 계산에서 분모(전체 테스트 수, 평균 불량률)가 0일 때. → 분모 0 가드 필수.
- **컬럼 누락:** 업로드 CSV에 필수 컬럼이 없을 때 KeyError. → 검증 모듈에서 누락 컬럼명 명시.
- **표본 부족:** 특정 조건 표본이 너무 적어 Lift가 과대평가. → 최소 표본 수 미만이면 "판단 불가(D)" 처리 + 경고.
- **날짜 형식:** `test_date` 파싱 실패/혼합 포맷. → `pd.to_datetime(errors=...)` 전략 통일.
- **한글 폰트 깨짐:** Plotly/PDF에서 한글 미표시. → Pretendard/Noto Sans KR 폰트 등록 확인.
- **비용 입력 음수/공란:** 비용 계산 NaN 전파. → 입력 검증 + 기본값 복원.
- **AI에 원본 CSV 전달 금지:** 요약 JSON만 전달(토큰·정보보호). → ai.md 규칙 준수.

---

## 해결 기록

### [1] pass_fail 결측값이 불량률을 왜곡
- 날짜: 2026-06-18
- 발생 위치: src/data/loader.py (prepare)
- 증상: 업로드 CSV의 pass_fail 결측(NaN) 행이 검증을 통과하고 `is_fail=False`로 집계 → 전체 불량률이 실제보다 낮게 나옴.
- 원인: 검증에서 `dropna().unique()`로 허용값만 비교해 결측 자체를 잡지 못함.
- 시도했으나 실패한 것: 없음(Codex R1 P1 지적 즉시 채택).
- 최종 해결책: ALLOWED 검사에서 `df[c].isna().any()`를 함께 차단. 숫자 컬럼은 `to_numeric` 후 결측 시 에러.
- 재발 방지: 검증을 테이블(NUMERIC/ALLOWED) 주도로 일반화. 신규 컬럼은 표에 추가만 하면 결측·이상값 자동 차단.
- 상태: 해결

### [2] 날짜별 추세가 입력 행 순서에 의존
- 날짜: 2026-06-18
- 발생 위치: src/analysis/engine.py (trend)
- 증상: 업로드 CSV가 날짜순이 아니면 delta·spike(전일 대비 급증)가 잘못 계산됨. 샘플은 정렬돼 있어 못 잡았음.
- 원인: `groupby(sort=False)` 결과를 그대로 diff/shift → 시간순 가정 위반.
- 최종 해결책: trend에서 `sort_values("test_date")` 후 계산.
- 재발 방지: 시간 의존 계산(diff/shift) 앞에는 항상 시간축 정렬을 명시. 검증 테스트에 셔플 케이스 포함.
- 상태: 해결

### [3] PDF 한글 폰트 깨짐 (reportlab)
- 날짜: 2026-06-18
- 발생 위치: src/report/pdf.py
- 증상: ① Noto CJK .ttc 등록 시 TTFError(postscript outline) → Helvetica 폴백 → 한글 미표시. ② CID 폰트로 해결 후에도 `·`,`→`,`※`가 □로 깨짐.
- 원인: ① reportlab TTFont은 TrueType만 지원, Noto CJK는 CFF(PostScript) 아웃라인이라 불가. ② Adobe-Korea1 CID 폰트에 일부 라틴/기호 글리프 없음.
- 시도했으나 실패한 것: NotoSansCJK-Regular.ttc subfontIndex 0/1/2 모두 TTFError(재시도 금지).
- 최종 해결책: reportlab 내장 CID 폰트 `UnicodeCIDFont("HYGothic-Medium")` 사용(파일 불필요). 미지원 기호는 `_san()`으로 안전 문자 치환(`·`→` / `, `→`→`->`). TTF(.ttf) 한글 폰트는 보조 폴백.
- 재발 방지: PDF 텍스트는 항상 `_san` 경유. CID 폰트엔 TTF가 아닌 CFF .ttc 등록 시도 금지.
- 상태: 해결

### [4] PDF 표 폭이 프레임보다 넓어 우측 overflow
- 날짜: 2026-06-18
- 발생 위치: src/report/pdf.py (PAGE_W / SimpleDocTemplate)
- 증상: `colWidths`로 표 폭을 PAGE_W=A4-36mm(좌우 18mm 가정)로 줬는데 표가 페이지 프레임보다 넓어 우측이 잘릴 수 있음.
- 원인: SimpleDocTemplate에 left/rightMargin 미지정 → reportlab 기본 25.4mm 적용 → 실제 프레임 159mm인데 표는 174mm.
- 시도했으나 실패한 것: 없음(Codex R22 P2 지적 즉시 채택).
- 최종 해결책: SimpleDocTemplate에 `leftMargin=rightMargin=18*mm` 명시 → PAGE_W와 프레임 폭 일치(174=174mm).
- 재발 방지: colWidths 계산의 여백 가정과 Doc 여백을 항상 같은 상수로 묶어 둘 것.
- 상태: 해결
