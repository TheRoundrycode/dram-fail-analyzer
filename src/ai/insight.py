"""AI Insight Assistant (ai.md). AI는 원인 판정자가 아니다 — 분석 결과를 문장으로 정리만.
원본 CSV는 절대 전달하지 않는다. Python이 만든 요약 JSON만 입력.
API 미설정/실패 시 규칙 기반 문장으로 graceful fallback(앱이 죽지 않게)."""


def build_summary(res, ranked, combo):
    """AI 입력용 요약 JSON(원본 미포함). 상위 이상치·가설·권고만."""
    top = []
    for c in ("zone", "lot_id", "tester_id"):
        g = res.by_var.get(c)
        if g is not None and not g.empty:
            r = g.iloc[0]
            top.append(f"{r[c]} {r['fail_rate']}% (lift {r['lift']})")
    hyps = [{"name": r["hypothesis"], "score": r["total"], "confidence": r["confidence"]}
            for _, r in ranked.head(3).iterrows()]
    recos = list(dict.fromkeys(                       # 중복 제거, 상위 가설 근거 기반
        ["온도·전압 조건 분리 재검사", "Edge/Center 비교", "다른 Tester 교차 측정"]))
    return {"overall_fail_rate": res.fail_rate, "top_anomalies": top,
            "interaction": combo.get("interaction"), "interaction_label": combo.get("판정"),
            "hypotheses": hyps, "recommendations": recos}


def to_text(summary):
    """요약 JSON → 사람이 읽는 한국어 문장(규칙 기반). 원인 확정 표현 금지."""
    anomalies = ", ".join(summary["top_anomalies"]) or "뚜렷한 집중 구간 없음"
    hyps = summary["hypotheses"]
    h_txt = "; ".join(f"{h['name']}(점수 {h['score']}·확신도 {h['confidence']})" for h in hyps)
    recos = ", ".join(summary["recommendations"])
    return (
        f"전체 불량률은 {summary['overall_fail_rate']}%이며, 불량은 무작위라기보다 "
        f"{anomalies} 등 특정 조건에 집중되는 경향을 보입니다. "
        f"복합 조건의 Interaction Score는 {summary['interaction']}로 '{summary['interaction_label']}' 수준입니다. "
        f"현재 데이터만으로 원인을 확정할 수는 없으나, 우선 검토가 필요한 가능성은 {h_txt}입니다. "
        f"신뢰도를 높이기 위해 다음을 권고합니다: {recos}. "
        f"※ 본 해설은 원인을 단정하지 않으며 Python 분석 결과를 요약한 보조 정보입니다."
    )


def insight(res, ranked, combo):
    """요약 JSON + 문장 동시 반환(UI·리포트 공용)."""
    s = build_summary(res, ranked, combo)
    return s, to_text(s)
