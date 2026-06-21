"""리포트 페이로드 빌더. 전체 분석을 한 번 실행해 payload(dict)로 모은다.
계산 로직은 각 모듈(SSOT)에 그대로 위임 — 여기서 재구현하지 않는다.
화면(app)과 리포트(excel/pdf)가 동일 payload를 공유해 수치 불일치를 막는다."""
from src.analysis.classify import classify
from src.analysis.confidence import reliability
from src.analysis.confounding import confounding
from src.analysis.engine import analyze
from src.analysis.hypothesis import score, trace
from src.analysis.interaction import interaction
from src.analysis.monitor import action_effect, recurrence
from src.analysis.planner import plan
from src.analysis.retest import transition
from src.analysis.spc import control_chart
from src.analysis.wafermap import wafermap
from src.ai.insight import insight
from src.cost.model import cost_effect
from src.common.config_loader import load as cfg
from src.io_analysis.io import candidates


def collect(df, cost_inp=None):
    """정제 df(+선택 비용 입력) → 리포트용 payload. 단일 진입점."""
    res = analyze(df)
    ranked = score(df, res)
    evidence_trace = trace(df, res)
    confound = confounding(df, res)
    confidence = reliability(res)
    verify_plan = plan(ranked)
    cls = classify(ranked)
    singles, combo = interaction(df, res.fail_rate)
    io_tbls, io_cands = candidates(df, res)
    ae = action_effect(df, res)
    rec = recurrence(df, res)
    retest_matrix = transition(df)
    wmap = wafermap(df, res)
    spc = control_chart(res)
    summary, text = insight(res, ranked, combo)

    inp = {k: float(v) for k, v in cfg("cost_defaults").items() if k != "currency"}
    if cost_inp:
        inp.update(cost_inp)
    eff = cost_effect(res, inp)

    return {"res": res, "ranked": ranked, "trace": evidence_trace, "confounding": confound,
            "confidence": confidence, "verify_plan": verify_plan,
            "cls": cls, "singles": singles, "combo": combo,
            "io_tables": io_tbls, "io_candidates": io_cands, "action_effect": ae,
            "retest_matrix": retest_matrix, "wafermap": wmap, "spc": spc, "recurrence": rec,
            "cost": eff, "ai_summary": summary, "ai_text": text}
