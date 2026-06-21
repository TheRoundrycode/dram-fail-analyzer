"""Excel 리포트 (openpyxl). payload → .xlsx bytes. 시트별 분석 결과."""
from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows

HEAD_FILL = PatternFill("solid", fgColor="1F2A37")
HEAD_FONT = Font(color="FFFFFF", bold=True)


def _sheet(wb, title, df):
    ws = wb.create_sheet(title[:31])
    for row in dataframe_to_rows(df.fillna("-"), index=False, header=True):
        ws.append(row)
    for c in ws[1]:
        c.fill, c.font = HEAD_FILL, HEAD_FONT
    return ws


def write_excel(payload):
    wb = Workbook()
    wb.remove(wb.active)
    res = payload["res"]

    _sheet(wb, "요약", pd.DataFrame({
        "항목": ["전체 테스트 수", "Fail 수", "불량률(%)", "정상률(%)", "이상 감지 구간"],
        "값": [res.n_total, res.n_fail, res.fail_rate, res.pass_rate,
               int(res.trend["spike"].sum())]}))
    _sheet(wb, "날짜별추세", res.trend)

    frames = []
    for col, g in res.by_var.items():
        gg = g.rename(columns={col: "그룹"}).copy()
        gg.insert(0, "변수", col)
        frames.append(gg)
    _sheet(wb, "변수별불량률", pd.concat(frames, ignore_index=True))
    if not payload["confidence"].empty:
        _sheet(wb, "통계신뢰도", payload["confidence"])

    _sheet(wb, "가설Ranking", payload["ranked"].reset_index(names="순위"))
    _sheet(wb, "EvidenceTrace", payload["trace"])
    if not payload["confounding"].empty:
        _sheet(wb, "교란점검", payload["confounding"])
    if not payload["verify_plan"].empty:
        _sheet(wb, "다음검증계획", payload["verify_plan"])
    _sheet(wb, "해결분류조치", payload["cls"])
    _sheet(wb, "복합조건", payload["singles"])
    if payload["io_candidates"] is not None:
        _sheet(wb, "IO후보", payload["io_candidates"])
    wm = payload.get("wafermap")
    if wm:
        _sheet(wb, "WaferMap후보", wm["candidates"])
    sp = payload.get("spc")
    if sp:
        _sheet(wb, "SPC관리도", sp["chart"])
        _sheet(wb, "SPC신호", sp["signals"])
    rt = payload.get("retest_matrix") or {}
    if rt:
        frames = [t.assign(차원=label) for label, t in rt.items()]
        _sheet(wb, "재검사전환", pd.concat(frames, ignore_index=True))
    if not payload["recurrence"].empty:
        _sheet(wb, "재발감시", payload["recurrence"])
    cost = payload["cost"]
    _sheet(wb, "비용효과", pd.DataFrame({"항목": list(cost), "금액": list(cost.values())}))
    _sheet(wb, "AI요약", pd.DataFrame({"AI Insight": [payload["ai_text"]]}))

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
