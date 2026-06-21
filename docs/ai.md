# ai.md — AI Insight Assistant

> 담당 모듈: `src/ai/`  ·  관련 Phase: 4
> **AI는 원인 판정자가 아니다.** Python 분석 결과를 사람이 읽기 쉬운 문장으로 정리하는 보조 역할만.

## 1. 역할 (생성 항목)
분석 요약 · 추가 검증 질문 · 원인 가설별 해석 · 조치 전략 문장화 · 재발 방지 제안 · 보고서 문장 초안 · 비전공자용 설명.

## 2. 입력 규칙 ★중요★
- **원본 CSV를 AI에 절대 전달하지 않는다.** Python이 계산한 **요약 JSON만** 전달.
- 입력 예시:
```json
{
  "overall_fail_rate": 3.27,
  "top_anomalies": ["LOT_C fail rate 7.6%", "Edge zone fail rate 13.6%", "85C 0.95V retention fail 14.2%"],
  "hypotheses": [{"name": "고온·저전압 데이터 유지 문제 가능성", "score": 72, "confidence": "중간"}],
  "recommendations": ["온도·전압 조건 재검사", "Edge/Center 비교", "다른 Tester 교차 측정"]
}
```
- 요약 JSON은 [analysis.md](analysis.md) §11 표준 결과 객체에서 직렬화.

## 3. 출력 원칙
- 원인 **확정 금지.** "~가능성", "~우선 검증 필요" 어조 고정.
- 출력 예시: "불량은 무작위라기보다 특정 lot·Edge·고온저전압·Retention에 집중되어 있습니다.
  현재 데이터만으로 원인을 확정할 수 없으나, 제품 동작 마진 부족 가능성과 원판 위치 의존성 가능성을 우선 검증할 필요가 있습니다."

## 4. 구현 메모
- 기술: Claude API 또는 수동 프롬프트 기반(MVP). API 키는 코드 하드코딩 금지 → 환경변수.
- 프롬프트 템플릿은 `src/ai/prompts/`에 분리(파일). 모델 응답은 화면 §10 AI Insight에 표시.
- API 실패/미설정 시 graceful fallback: 규칙 기반 템플릿 문장으로 대체(앱이 죽지 않게).
- 토큰 절약: 요약 JSON만, 길이 제한.
