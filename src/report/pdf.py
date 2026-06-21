"""PDF 리포트 (reportlab). payload → .pdf bytes. 한글 폰트 OS별 탐색 등록.
report.md 목차 구조. 폰트 없으면 Helvetica fallback(한글 미표시 가능)."""
import os
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# 한글 렌더링: reportlab 내장 CID 폰트 우선(파일 불필요). 실패 시 TrueType(.ttf) 한글 폰트 탐색.
# 주의: Noto CJK .ttc는 CFF 아웃라인이라 reportlab TTFont 미지원 → 후보에서 제외.
CID_FONTS = ["HYGothic-Medium", "HYSMyeongJo-Medium"]
TTF_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/AppleGothic.ttf",
    "C:/Windows/Fonts/malgun.ttf",
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
]


def _font():
    for name in CID_FONTS:
        try:
            pdfmetrics.registerFont(UnicodeCIDFont(name))
            return name
        except Exception:
            continue
    for path in TTF_CANDIDATES:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont("KR", path))
                return "KR"
            except Exception:
                continue
    return "Helvetica"


# CID 한글 폰트(Adobe-Korea1)에 없는 일부 기호 → 안전 문자로 치환(□ 깨짐 방지).
_SUB = {"·": " / ", "→": "->", "※": "*", "↑": "(상승)", "≥": ">=", "≤": "<="}


def _san(s):
    s = str(s)
    for a, b in _SUB.items():
        s = s.replace(a, b)
    return s


def _P(text, style):
    return Paragraph(_san(text), style)


PAGE_W = A4[0] - 36 * mm                          # 사용 가능 가로폭(좌우 18mm 여백)


def _table(df, font, maxrows=15):
    """긴 한글 셀을 Paragraph로 래핑 + 컬럼폭 명시 → 표가 터지지 않고 줄바꿈된다."""
    body_s = ParagraphStyle("c", fontName=font, fontSize=7, leading=9,
                            textColor=colors.HexColor("#0F172A"))
    head_s = ParagraphStyle("h", fontName=font, fontSize=7, leading=9, textColor=colors.white)
    head = [Paragraph(_san(str(c)), head_s) for c in df.columns]
    sub = df.head(maxrows).fillna("-").astype(str).values.tolist()
    body = [[Paragraph(_san(v), body_s) for v in r] for r in sub]
    n = len(df.columns)
    t = Table([head] + body, repeatRows=1, colWidths=[PAGE_W / n] * n)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2A37")),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def build_pdf(payload):
    font = _font()
    ss = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=ss["Title"], fontName=font, fontSize=18)
    head = ParagraphStyle("h", parent=ss["Heading2"], fontName=font, fontSize=12,
                          textColor=colors.HexColor("#0F172A"))
    body = ParagraphStyle("b", parent=ss["Normal"], fontName=font, fontSize=9, leading=14)
    res, el = payload["res"], []

    def sec(t):
        el.extend([Spacer(1, 8), _P(t, head), Spacer(1, 4)])

    el.append(_P("DRAM Fail Analyzer 분석 리포트", title))
    el.append(_P("가상 데이터 기반 · 원인은 가능성 점수 · 비용은 가정 추정치", body))

    sec("1. 전체 불량 현황")
    el.append(_P(f"전체 테스트 {res.n_total:,}건 · 불량률 {res.fail_rate}% · "
                 f"정상률 {res.pass_rate}% · 이상 감지 {int(res.trend['spike'].sum())}구간", body))
    sec("2. 날짜별 불량률 추이")
    el.append(_table(res.trend, font))
    conf = payload.get("confidence")
    if conf is not None and not conf.empty:
        sec("2-1. 통계 신뢰도 (Wilson CI · 표본 부족 과대해석 방지)")
        el.append(_table(conf, font))
    sp = payload.get("spc")
    if sp and not sp["signals"].empty:
        sec("2-2. SPC 관리도 신호 (관리한계는 통계 기준 · 공정 기준 아님)")
        el.append(_table(sp["signals"], font))
    sec("3. 원인 가설 Ranking (확정 아님)")
    el.append(_table(payload["ranked"].reset_index(names="순위"), font))
    sec("3-1. Evidence Trace (점수 산출 근거 · 원인 확정 아님)")
    el.append(_table(payload["trace"][["code", "evidence", "strength", "weight", "contribution"]], font, maxrows=20))
    cf = payload.get("confounding")
    if cf is not None and not cf.empty:
        sec("3-2. Confounding Check (교란 변수 배제 — 단정 회피)")
        el.append(_table(cf, font))
    sec("4. 해결 가능성 · 조치")
    el.append(_table(payload["cls"][["code", "solvability", "immediate", "root"]], font))
    vp = payload.get("verify_plan")
    if vp is not None and not vp.empty:
        sec("4-1. 다음 검증 계획 (원인 단정 아님 · 다음 실험 제시)")
        el.append(_table(vp, font))
    sec("5. 복합 조건 · Interaction")
    el.append(_table(payload["singles"], font))
    el.append(_P(f"조합 Interaction Score {payload['combo']['interaction']} "
                 f"→ {payload['combo']['판정']}", body))
    if payload["io_candidates"] is not None:
        sec("6. I/O·접점 이상 후보")
        el.append(_table(payload["io_candidates"], font))
    wm = payload.get("wafermap")
    if wm:
        sec("5-1. Wafer Map 공간 패턴 (위치 의존성 후보 — 공정 단정 아님)")
        el.append(_table(wm["candidates"], font))
    rt = payload.get("retest_matrix") or {}
    if "불량코드" in rt:
        sec("6-1. Retest 전환 — 불량코드별 (재현성 신호, 원인 확정 아님)")
        el.append(_table(rt["불량코드"][["group", "retested", "fail_to_pass", "fail_to_fail", "원인 후보"]], font))
    if not payload["recurrence"].empty:
        sec("7. 재발 감시 경고")
        el.append(_table(payload["recurrence"], font))
    cost = payload["cost"]
    sec("8. 예상 비용 효과 (가정값 추정)")
    el.append(_P(f"총 예상 효과 {cost['total']:,}원 "
                 f"(현재 손실 {cost['current_loss']:,} → 조치 후 {cost['after_loss']:,})", body))
    sec("9. AI Insight")
    el.append(_P(payload["ai_text"], body))
    sec("한계 및 추가 검증 필요 사항")
    el.append(_P("실제 기업 데이터가 아닌 가상 데이터 기반이며, AI는 원인을 확정하지 않습니다. "
                 "비용 효과는 사용자 입력 가정값 기반 추정치이고, 원인은 가능성 점수·확신도로만 표현합니다.", body))

    def footer(canvas, doc):                       # 머리말/꼬리말 + 페이지 번호
        canvas.saveState()
        canvas.setFont(font, 8)
        canvas.setFillColor(colors.HexColor("#94A3B8"))
        canvas.drawString(18 * mm, 11 * mm, _san("DRAM Fail Analyzer · 가상 데이터 기반 추정"))
        canvas.drawRightString(A4[0] - 18 * mm, 11 * mm, str(doc.page))
        canvas.restoreState()

    buf = BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                      topMargin=18 * mm, bottomMargin=20 * mm).build(
        el, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
