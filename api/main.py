"""FastAPI 백엔드 — 기존 Python 분석 엔진(src)을 JSON API로 노출.
계산은 builder.collect()에 위임(재구현 0, SSOT). 프론트(web)가 이 API를 소비한다.
실행: 프로젝트 루트에서  uvicorn api.main:app --reload --port 8000"""
import io
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

sys.path.append(str(Path(__file__).resolve().parents[1]))  # src 임포트용

from src.data.loader import prepare           # noqa: E402
from src.data.sample import generate          # noqa: E402
from src.report.builder import collect         # noqa: E402
from src.report.excel import write_excel       # noqa: E402
from src.report.pdf import build_pdf           # noqa: E402

app = FastAPI(title="DRAM Fail Analyzer API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def clean(o):
    """payload 전체를 재귀적으로 JSON-safe 변환: NaN/Inf→None, np타입·Timestamp 정규화."""
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, pd.Timestamp):
        return o.date().isoformat()
    if hasattr(o, "isoformat"):
        return o.isoformat()
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return None if not math.isfinite(f) else f
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def recs(df):
    return df.to_dict(orient="records")   # 변환은 clean()이 최종 일괄 처리


def _payload(df):
    p = collect(df)
    res = p["res"]
    fails = df[df["is_fail"]]
    fc = fails.loc[fails["fail_code"] != "", "fail_code"].value_counts()
    io_c = p["io_candidates"]
    return clean({
        "overall": {"n_total": res.n_total, "n_fail": res.n_fail,
                    "fail_rate": res.fail_rate, "pass_rate": res.pass_rate,
                    "anomaly_count": int(res.trend["spike"].sum()), "warnings": res.warnings},
        "trend": recs(res.trend.assign(test_date=res.trend["test_date"].astype(str))),
        "by_var": {c: recs(g.rename(columns={c: "group"})) for c, g in res.by_var.items()},
        "fail_code_dist": [{"code": k, "count": int(v)} for k, v in fc.items()],
        "hypotheses": recs(p["ranked"].reset_index(names="rank")),
        "evidence_trace": recs(p["trace"]),
        "confounding": recs(p["confounding"]),
        "confidence": recs(p["confidence"]),
        "verify_plan": recs(p["verify_plan"]),
        "solvability": recs(p["cls"]),
        "interaction": {"singles": recs(p["singles"]), "combo": p["combo"]},
        "io": {"candidates": recs(io_c) if io_c is not None else None,
               "tables": {c: recs(g.rename(columns={c: "group"})) for c, g in (p["io_tables"] or {}).items()}
               if p["io_tables"] else None},
        "action_effect": p["action_effect"],
        "retest_matrix": {label: recs(t) for label, t in p["retest_matrix"].items()},
        "wafermap": ({k: recs(v) for k, v in p["wafermap"].items()} if p["wafermap"] else None),
        "spc": ({"chart": recs(p["spc"]["chart"]), "signals": recs(p["spc"]["signals"]),
                 "center": p["spc"]["center"]} if p["spc"] else None),
        "recurrence": recs(p["recurrence"]),
        "cost": p["cost"],
        "ai": {"summary": p["ai_summary"], "text": p["ai_text"]},
    })


def _read(file_bytes):
    """업로드 바이트 → 정제 df. 파싱·검증 실패 모두 400 + 한글 detail로."""
    try:
        df = pd.read_csv(io.BytesIO(file_bytes))
    except Exception:
        raise HTTPException(status_code=400, detail="CSV 파일을 읽을 수 없습니다. 형식과 인코딩(UTF-8)을 확인하세요.")
    try:
        return prepare(df)                      # 검증 오류는 loader의 한글 메시지 유지
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


def _stream(kind, p):
    if kind == "excel":
        return StreamingResponse(io.BytesIO(write_excel(p)), media_type=XLSX,
                                 headers={"Content-Disposition": "attachment; filename=dram_report.xlsx"})
    return StreamingResponse(io.BytesIO(build_pdf(p)), media_type="application/pdf",
                             headers={"Content-Disposition": "attachment; filename=dram_report.pdf"})


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/analyze/sample")
def analyze_sample():
    return _payload(prepare(generate()))


@app.post("/api/analyze")
async def analyze_upload(file: UploadFile = File(...)):
    return _payload(_read(await file.read()))


@app.get("/api/report/{kind}")
def report_sample(kind: str):
    return _stream(kind, collect(prepare(generate())))


@app.post("/api/report/{kind}")
async def report_upload(kind: str, file: UploadFile = File(...)):
    return _stream(kind, collect(_read(await file.read())))
