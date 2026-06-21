"""공통 Plotly 차트 헬퍼. 화면마다 plotly 코드 복붙 금지 — 여기 함수만 호출."""
import plotly.express as px
import plotly.graph_objects as go

NORMAL, ABNORMAL, BASE = "#3B82F6", "#EF4444", "#94A3B8"
_LAYOUT = dict(plot_bgcolor="white", margin=dict(t=40, l=10, r=10, b=10))


def bar_top(df, x, y, baseline=None, n=10, title=""):
    d = df.head(n)
    colors = [ABNORMAL if baseline is not None and v > baseline else NORMAL for v in d[y]]
    fig = go.Figure(go.Bar(x=d[x].astype(str), y=d[y], marker_color=colors))
    if baseline is not None:
        fig.add_hline(y=baseline, line_dash="dot", line_color=BASE)
    return fig.update_layout(title=title, **_LAYOUT)


def line_trend(df, x, y, baseline=None, title=""):
    fig = px.line(df, x=x, y=y, markers=True)
    fig.update_traces(line_color=NORMAL)
    if baseline is not None:
        fig.add_hline(y=baseline, line_dash="dot", line_color=BASE)
    return fig.update_layout(title=title, **_LAYOUT)


def control(chart, title=""):
    """SPC p-chart — 불량률 + 중심선/UCL/LCL + 이탈점 강조."""
    d = chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d["test_date"], y=d["fail_rate"], mode="lines+markers",
                             name="불량률", line=dict(color=NORMAL, width=2.5)))
    for col, name in [("ucl", "UCL"), ("lcl", "LCL")]:
        fig.add_trace(go.Scatter(x=d["test_date"], y=d[col], mode="lines", name=name,
                                 line=dict(color=ABNORMAL, dash="dash", width=1)))
    fig.add_trace(go.Scatter(x=d["test_date"], y=d["center"], mode="lines", name="중심선",
                             line=dict(color=BASE, dash="dot", width=1)))
    o = d[d["out"]]
    if len(o):
        fig.add_trace(go.Scatter(x=o["test_date"], y=o["fail_rate"], mode="markers",
                                 name="이탈", marker=dict(color=ABNORMAL, size=11)))
    return fig.update_layout(title=title, **_LAYOUT)


def heatmap(grid, title=""):
    """Wafer Map 히트맵 — grid(x,y,fail_rate) → 2D 불량률 히트맵."""
    piv = grid.pivot(index="y", columns="x", values="fail_rate")
    fig = go.Figure(go.Heatmap(z=piv.values, x=list(piv.columns), y=list(piv.index),
                               colorscale="Blues", colorbar=dict(title="불량률%")))
    return fig.update_layout(title=title, yaxis=dict(autorange="reversed"), **_LAYOUT)


def bar_values(labels, values, title="", positive=NORMAL, negative=ABNORMAL):
    """라벨-값 막대(비용 효과 등). 음수는 빨강, 양수는 파랑."""
    colors = [negative if v < 0 else positive for v in values]
    fig = go.Figure(go.Bar(x=labels, y=values, marker_color=colors))
    return fig.update_layout(title=title, **_LAYOUT)
