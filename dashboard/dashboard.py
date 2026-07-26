"""
Dashboard for TeleFlow AI.
Renders operational analytics using Plotly charts and live DB data.
"""

import json
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from database.db import get_session, init_db
from database.models import RequestRecord
from utils.audit import get_all_audit_logs


# ── Colour palette ─────────────────────────────────────────────────────────────
URGENCY_COLORS = {
    "Low":      "#10b981",
    "Medium":   "#f59e0b",
    "High":     "#ef4444",
    "Critical": "#7c3aed",
}

TYPE_COLORS = {
    "Billing Issue":        "#3b82f6",
    "Technical Support":    "#f97316",
    "Service Modification": "#8b5cf6",
}

CHART_BG    = "rgba(0,0,0,0)"
PAPER_BG    = "rgba(0,0,0,0)"
FONT_COLOR  = "#e2e8f0"
GRID_COLOR  = "rgba(255,255,255,0.08)"


def _load_records():
    init_db()
    session = get_session()
    try:
        records = session.query(RequestRecord).order_by(RequestRecord.created_at.desc()).all()
        return records
    finally:
        session.close()


def _make_df(records) -> pd.DataFrame:
    if not records:
        return pd.DataFrame()
    rows = []
    for r in records:
        rows.append({
            "Ticket ID":   r.ticket_id,
            "Type":        r.request_type,
            "Urgency":     r.urgency,
            "Confidence":  r.confidence,
            "Department":  r.department,
            "Status":      r.status,
            "Priority":    r.priority,
            "Human Review": "Yes" if r.human_review_required else "No",
            "Date":        r.created_at.strftime("%Y-%m-%d") if r.created_at else "—",
            "Time":        r.created_at.strftime("%H:%M:%S") if r.created_at else "—",
        })
    return pd.DataFrame(rows)


def _chart_layout(title: str):
    return dict(
        title=dict(text=title, font=dict(color=FONT_COLOR, size=15, family="Inter, sans-serif")),
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=CHART_BG,
        font=dict(color=FONT_COLOR, family="Inter, sans-serif"),
        margin=dict(l=20, r=20, t=50, b=20),
        legend=dict(font=dict(color=FONT_COLOR)),
        hoverlabel=dict(
            bgcolor="#111827",
            bordercolor="#334155",
            font=dict(color=FONT_COLOR, family="Inter, sans-serif"),
        ),
    )


# ── Shared dashboard CSS (safe to inject repeatedly; scoped via unique classes) ─
def _inject_dashboard_css():
    st.markdown("""
    <style>
    .fp-kpi-card {
        border-radius: 14px;
        padding: 20px 14px;
        text-align: center;
        margin-bottom: 4px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        backdrop-filter: blur(6px);
    }
    .fp-kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 28px rgba(0,0,0,0.25);
    }
    .fp-kpi-value {
        font-size: 30px;
        font-weight: 800;
        font-family: 'JetBrains Mono', monospace;
        letter-spacing: -0.5px;
    }
    .fp-kpi-label {
        font-size: 11.5px;
        color: #94a3b8;
        margin-top: 6px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        font-weight: 600;
    }
    .fp-section-title {
        display:flex; align-items:center; gap:10px;
        margin: 28px 0 14px;
        font-size: 19px; font-weight: 800; color:#e2e8f0;
        letter-spacing: -0.2px;
    }
    .fp-section-title .fp-chip {
        width:34px; height:34px; border-radius:10px;
        background: linear-gradient(135deg, rgba(99,102,241,0.18), rgba(139,92,246,0.18));
        border: 1px solid rgba(99,102,241,0.3);
        display:flex; align-items:center; justify-content:center;
        font-size:16px; flex-shrink:0;
    }
    .fp-audit-row {
        display: flex; gap: 14px; align-items: flex-start;
        padding: 10px 14px; border-radius: 10px;
        border-bottom: 1px solid rgba(255,255,255,0.05);
        transition: background 0.15s ease;
    }
    .fp-audit-row:hover { background: rgba(99,102,241,0.05); }
    .fp-audit-time { color:#64748b; font-size:12px; min-width:76px; font-family:'JetBrains Mono', monospace; }
    .fp-audit-ticket { color:#818cf8; font-size:12px; min-width:110px; font-family:'JetBrains Mono', monospace; font-weight:600; }
    .fp-audit-action { color:#e2e8f0; font-size:13px; font-weight:600; min-width:140px; }
    .fp-audit-detail { color:#94a3b8; font-size:12.5px; }
    .fp-chart-card {
        background: rgba(15,23,42,0.55);
        border: 1px solid rgba(99,102,241,0.15);
        border-radius: 16px;
        padding: 12px 8px 4px;
        margin-bottom: 8px;
    }
    </style>
    """, unsafe_allow_html=True)


def _kpi_card(color: str, bg1: str, bg2: str, border: str, value, label: str) -> str:
    return f"""
    <div class="fp-kpi-card" style="background: linear-gradient(150deg, {bg1}, {bg2}); border: 1px solid {border};">
        <div class="fp-kpi-value" style="color:{color};">{value}</div>
        <div class="fp-kpi-label">{label}</div>
    </div>
    """


def _section_title(icon: str, text: str) -> str:
    return f'<div class="fp-section-title"><span class="fp-chip">{icon}</span> {text}</div>'


def render_dashboard():
    _inject_dashboard_css()

    st.markdown("""
    <div style="padding: 6px 0 18px;">
        <div style="display:inline-flex; align-items:center; gap:8px; padding:5px 14px;
                    background: rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.3);
                    border-radius:999px; color:#a5b4fc; font-size:11.5px; font-weight:600;
                    margin-bottom:12px; letter-spacing:0.3px;">📡 Live Data</div>
        <h2 style="margin:0; font-size:28px; font-weight:800; color:#e2e8f0; letter-spacing:-0.5px;">
            📊 Operations Dashboard
        </h2>
        <div style="color:#64748b; font-size:13.5px; margin-top:4px;">
            Real-time insight into request volume, urgency, and workflow outcomes
        </div>
    </div>
    """, unsafe_allow_html=True)

    records = _load_records()

    if not records:
        st.info("No requests have been processed yet. Submit a request to populate the dashboard.")
        return

    df = _make_df(records)

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    total    = len(records)
    billing  = df[df["Type"] == "Billing Issue"].shape[0]
    tech     = df[df["Type"] == "Technical Support"].shape[0]
    service  = df[df["Type"] == "Service Modification"].shape[0]
    low      = df[df["Urgency"] == "Low"].shape[0]
    medium   = df[df["Urgency"] == "Medium"].shape[0]
    high     = df[df["Urgency"] == "High"].shape[0]
    critical = df[df["Urgency"] == "Critical"].shape[0]
    human_r  = df[df["Human Review"] == "Yes"].shape[0]

    st.markdown(_section_title("📈", "Overview"), unsafe_allow_html=True)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(_kpi_card("#60a5fa", "#1e293b", "#0f172a", "#334155", total, "Total Requests"), unsafe_allow_html=True)
    with col2:
        st.markdown(_kpi_card("#34d399", "#1e293b", "#0f172a", "#334155", billing, "Billing Issues"), unsafe_allow_html=True)
    with col3:
        st.markdown(_kpi_card("#fb923c", "#1e293b", "#0f172a", "#334155", tech, "Technical"), unsafe_allow_html=True)
    with col4:
        st.markdown(_kpi_card("#a78bfa", "#1e293b", "#0f172a", "#334155", service, "Service Mod"), unsafe_allow_html=True)
    with col5:
        st.markdown(_kpi_card("#f87171", "#1e293b", "#0f172a", "#334155", human_r, "Human Review"), unsafe_allow_html=True)

    st.markdown("<div style='height:22px;'></div>", unsafe_allow_html=True)
    st.markdown(_section_title("🚦", "By Urgency"), unsafe_allow_html=True)

    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        st.markdown(_kpi_card("#4ade80", "#052e16", "#0f172a", "#166534", low, "🟢 Low"), unsafe_allow_html=True)
    with col_b:
        st.markdown(_kpi_card("#fbbf24", "#451a03", "#0f172a", "#92400e", medium, "🟡 Medium"), unsafe_allow_html=True)
    with col_c:
        st.markdown(_kpi_card("#f87171", "#450a0a", "#0f172a", "#991b1b", high, "🔴 High"), unsafe_allow_html=True)
    with col_d:
        st.markdown(_kpi_card("#c084fc", "#2e1065", "#0f172a", "#6d28d9", critical, "🟣 Critical"), unsafe_allow_html=True)

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    st.markdown(_section_title("📊", "Distribution"), unsafe_allow_html=True)

    col_left, col_right = st.columns(2)

    # Request Type Donut
    with col_left:
        st.markdown('<div class="fp-chart-card">', unsafe_allow_html=True)
        type_counts = df["Type"].value_counts().reset_index()
        type_counts.columns = ["Type", "Count"]
        fig_type = go.Figure(data=[go.Pie(
            labels=type_counts["Type"],
            values=type_counts["Count"],
            hole=0.55,
            marker=dict(colors=[TYPE_COLORS.get(t, "#64748b") for t in type_counts["Type"]],
                        line=dict(color="#0f172a", width=2)),
        )])
        fig_type.update_traces(textfont=dict(color=FONT_COLOR, size=12))
        fig_type.update_layout(**_chart_layout("Request Type Distribution"))
        st.plotly_chart(fig_type, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Urgency Donut
    with col_right:
        st.markdown('<div class="fp-chart-card">', unsafe_allow_html=True)
        urg_counts = df["Urgency"].value_counts().reset_index()
        urg_counts.columns = ["Urgency", "Count"]
        fig_urg = go.Figure(data=[go.Pie(
            labels=urg_counts["Urgency"],
            values=urg_counts["Count"],
            hole=0.55,
            marker=dict(colors=[URGENCY_COLORS.get(u, "#64748b") for u in urg_counts["Urgency"]],
                        line=dict(color="#0f172a", width=2)),
        )])
        fig_urg.update_traces(textfont=dict(color=FONT_COLOR, size=12))
        fig_urg.update_layout(**_chart_layout("Urgency Distribution"))
        st.plotly_chart(fig_urg, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Daily Requests Bar Chart
    daily = df.groupby(["Date", "Type"]).size().reset_index(name="Count")
    if not daily.empty:
        st.markdown(_section_title("📅", "Volume Over Time"), unsafe_allow_html=True)
        st.markdown('<div class="fp-chart-card">', unsafe_allow_html=True)
        fig_daily = px.bar(
            daily,
            x="Date",
            y="Count",
            color="Type",
            color_discrete_map=TYPE_COLORS,
            barmode="stack",
            labels={"Count": "Requests", "Date": ""},
        )
        fig_daily.update_layout(**_chart_layout("Daily Request Volume by Type"))
        fig_daily.update_xaxes(gridcolor=GRID_COLOR)
        fig_daily.update_yaxes(gridcolor=GRID_COLOR)
        fig_daily.update_traces(marker_line_width=0)
        st.plotly_chart(fig_daily, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Recent Requests Table ─────────────────────────────────────────────────
    st.markdown(_section_title("📋", "Recent Requests"), unsafe_allow_html=True)
    display_df = df[["Ticket ID", "Type", "Urgency", "Confidence", "Status", "Human Review", "Date", "Time"]].copy()
    display_df["Confidence"] = display_df["Confidence"].apply(lambda x: f"{x:.0f}%")
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ── Audit Log ─────────────────────────────────────────────────────────────
    st.markdown(_section_title("🔍", "Recent Audit Log"), unsafe_allow_html=True)
    logs = get_all_audit_logs(limit=50)
    if logs:
        st.markdown(
            '<div style="background:rgba(15,23,42,0.55); border:1px solid rgba(99,102,241,0.15); '
            'border-radius:16px; padding:8px 10px;">',
            unsafe_allow_html=True,
        )
        for log in logs:
            ts  = log.timestamp.strftime("%H:%M:%S") if log.timestamp else "—"
            tid = log.ticket_id
            act = log.action
            det = log.details or ""
            st.markdown(
                f"""
                <div class="fp-audit-row">
                    <span class="fp-audit-time">{ts}</span>
                    <span class="fp-audit-ticket">{tid}</span>
                    <span class="fp-audit-action">{act}</span>
                    <span class="fp-audit-detail">{det}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("No audit logs yet.")