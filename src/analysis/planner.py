"""Next Verification Planner (advanced_plan §H). 상위 가설별 '다음 검증'을 자동 생성한다.
원인 단정 대신 다음 실험/검증 질문 제시. config/verification_plan.yaml 표 주도. ranked(가설 순위) 입력."""
import pandas as pd

from src.common.config_loader import load as cfg


def plan(ranked, top=3):
    """상위 top 가설의 다음 검증 단계 표(우선순위·원인 가설·확신도·다음 검증)."""
    vp = cfg("verification_plan")
    rows = []
    for rank, r in ranked.head(top).iterrows():
        for step in vp.get(r["code"], []):
            rows.append({"우선순위": int(rank), "원인 가설": r["hypothesis"],
                         "확신도": r["confidence"], "다음 검증": step})
    return pd.DataFrame(rows, columns=["우선순위", "원인 가설", "확신도", "다음 검증"])
