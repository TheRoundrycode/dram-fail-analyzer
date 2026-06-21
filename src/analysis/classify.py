"""가설 → 해결 가능성(A~E) + 조치 전략(즉시/추가검증/근본/재발방지).
config/actions.yaml 표 주도(코드 분기 금지). 가설 순위표를 입력으로 받는다."""
import pandas as pd

from src.common.config_loader import load as cfg


def classify(ranked):
    a = cfg("actions")
    mp, sv = a["map"], a["solvability"]
    rows = []
    for _, r in ranked.iterrows():
        m = mp.get(r["code"], {})
        classes = " / ".join(f"{c}. {sv[c]['name']}" for c in m.get("solvability", []))
        rows.append({"code": r["code"], "hypothesis": r["hypothesis"], "total": r["total"],
                     "solvability": classes, "immediate": m.get("immediate", ""),
                     "verify": m.get("verify", ""), "root": m.get("root", ""),
                     "prevent": m.get("prevent", "")})
    return pd.DataFrame(rows)
