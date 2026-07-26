"""
TeleFlow AI – Intelligent Telecom Request Processing System
Main Streamlit Application Entry Point
"""

import os
import sys
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config (MUST be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="TeleFlow AI – Telecom Request Intelligence",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Import Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Global resets ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

* { scroll-behavior: smooth; }

/* ── Dark gradient background with subtle animated glow ── */
.stApp {
    background:
        radial-gradient(circle at 15% 0%, rgba(99, 102, 241, 0.08) 0%, transparent 45%),
        radial-gradient(circle at 85% 100%, rgba(139, 92, 246, 0.08) 0%, transparent 45%),
        linear-gradient(135deg, #0a0e1a 0%, #0d1526 50%, #0a0e1a 100%);
}

/* ── Hide default footer/menu clutter, keep it clean ── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

/* ── Main content max width & breathing room ── */
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 1200px !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1526 0%, #111827 100%) !important;
    border-right: 1px solid rgba(99, 102, 241, 0.2) !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding-bottom: 60px;
}

/* ── Remove default header ── */
header[data-testid="stHeader"] { background: transparent; }

/* ── Text areas ── */
.stTextArea textarea {
    background: rgba(15, 23, 42, 0.8) !important;
    border: 1.5px solid rgba(99, 102, 241, 0.25) !important;
    border-radius: 14px !important;
    color: #e2e8f0 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14.5px !important;
    line-height: 1.6 !important;
    padding: 16px !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
}
.stTextArea textarea:focus {
    border-color: rgba(99, 102, 241, 0.8) !important;
    box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.12) !important;
}
.stTextArea textarea::placeholder { color: #475569 !important; }

/* ── Selectbox / dropdown ── */
[data-testid="stSelectbox"] > div > div {
    background: rgba(15, 23, 42, 0.8) !important;
    border: 1.5px solid rgba(99, 102, 241, 0.25) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 32px !important;
    font-weight: 600 !important;
    font-size: 15px !important;
    letter-spacing: 0.3px !important;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.35) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) scale(1.01) !important;
    box-shadow: 0 10px 28px rgba(99, 102, 241, 0.5) !important;
}
.stButton > button:active {
    transform: translateY(0) scale(0.99) !important;
}

/* ── Radio (sidebar nav) styled as pill nav ── */
[data-testid="stSidebar"] .stRadio > div {
    gap: 6px !important;
}
[data-testid="stSidebar"] .stRadio label {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 10px !important;
    padding: 10px 14px !important;
    width: 100%;
    transition: all 0.2s ease;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(99, 102, 241, 0.1);
    border-color: rgba(99, 102, 241, 0.3);
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(15, 23, 42, 0.6) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    gap: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #94a3b8 !important;
    border-radius: 8px !important;
    padding: 8px 20px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
}

/* ── Expanders ── */
.streamlit-expanderHeader {
    background: rgba(15, 23, 42, 0.6) !important;
    border: 1px solid rgba(99, 102, 241, 0.15) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
    font-weight: 500 !important;
}
.streamlit-expanderContent {
    background: rgba(15, 23, 42, 0.3) !important;
    border-radius: 0 0 12px 12px !important;
    border: 1px solid rgba(99, 102, 241, 0.1) !important;
    border-top: none !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border-radius: 14px !important;
    overflow: hidden !important;
    border: 1px solid rgba(99, 102, 241, 0.15) !important;
}

/* ── Info/Warning/Success/Error boxes ── */
.stAlert {
    border-radius: 12px !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
}

/* ── Spinner ── */
.stSpinner { color: #6366f1 !important; }
.stSpinner > div { border-top-color: #8b5cf6 !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: #0a0e1a; }
::-webkit-scrollbar-thumb { background: #334155; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #6366f1; }

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(99, 102, 241, 0.15);
    border-radius: 14px;
    padding: 16px 18px;
}
[data-testid="stMetricValue"] {
    color: #60a5fa !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}
[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
}

/* ── Section fade-in animation for results ── */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}
.fp-fade-in { animation: fadeInUp 0.45s ease both; }

/* ── Divider ── */
hr { border-color: rgba(255,255,255,0.06) !important; }
</style>
""", unsafe_allow_html=True)


# ── Imports after page config ─────────────────────────────────────────────────
from ai.gemini_classifier import classify_request
from workflow.workflow_engine import process_request
from database.db import init_db
from dashboard.dashboard import render_dashboard


# ── Initialise DB ─────────────────────────────────────────────────────────────
init_db()


# ═══════════════════════════════════════════════════════════════════════════════
#  HELPER COMPONENTS
# ═══════════════════════════════════════════════════════════════════════════════

def _urgency_badge(urgency: str) -> str:
    colors = {
        "Low":      ("#052e16", "#4ade80", "●"),
        "Medium":   ("#451a03", "#fbbf24", "●"),
        "High":     ("#450a0a", "#f87171", "▲"),
        "Critical": ("#2e1065", "#c084fc", "🔥"),
    }
    bg, fg, icon = colors.get(urgency, ("#1e293b", "#e2e8f0", "●"))
    return (
        f'<span style="background:{bg}; color:{fg}; border:1px solid {fg}66; '
        f'padding:4px 14px; border-radius:20px; font-size:12.5px; font-weight:700; '
        f'letter-spacing:0.3px; display:inline-flex; align-items:center; gap:6px;">'
        f'{icon} {urgency}</span>'
    )


def _type_badge(rtype: str) -> str:
    colors = {
        "Billing Issue":        ("#0c1a3a", "#60a5fa", "💳"),
        "Technical Support":    ("#1c0d00", "#fb923c", "🛠️"),
        "Service Modification": ("#1a0d2e", "#a78bfa", "🔧"),
    }
    bg, fg, icon = colors.get(rtype, ("#1e293b", "#e2e8f0", "📁"))
    return (
        f'<span style="background:{bg}; color:{fg}; border:1px solid {fg}66; '
        f'padding:4px 14px; border-radius:20px; font-size:12.5px; font-weight:700; '
        f'letter-spacing:0.3px; display:inline-flex; align-items:center; gap:6px;">'
        f'{icon} {rtype}</span>'
    )


def _confidence_bar(confidence: float) -> str:
    if confidence >= 85:
        color = "#4ade80"
    elif confidence >= 75:
        color = "#fbbf24"
    else:
        color = "#f87171"
    return (
        f'<div style="margin-top:8px;">'
        f'<div style="display:flex; justify-content:space-between; margin-bottom:6px;">'
        f'<span style="color:#94a3b8; font-size:12px; font-weight:500;">AI Confidence</span>'
        f'<span style="color:{color}; font-weight:800; font-size:15px;">{confidence:.0f}%</span>'
        f'</div>'
        f'<div style="background:#1e293b; border-radius:999px; height:9px; overflow:hidden;">'
        f'<div style="background:linear-gradient(90deg,{color}cc,{color}); width:{confidence}%; height:9px; '
        f'border-radius:999px; box-shadow:0 0 10px {color}66;"></div>'
        f'</div>'
        f'</div>'
    )


def _card(content: str, border_color: str = "#334155") -> str:
    return f"""
    <div class="fp-fade-in" style="
        background: rgba(15,23,42,0.7);
        border: 1px solid {border_color}55;
        border-left: 3px solid {border_color};
        border-radius: 14px;
        padding: 22px;
        margin-bottom: 16px;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    ">{content}</div>
    """


def _section_header(icon: str, title: str, subtitle: str = "") -> str:
    sub = f'<div style="color:#64748b; font-size:13px; margin-top:2px;">{subtitle}</div>' if subtitle else ""
    return f"""
    <div style="display:flex; align-items:center; gap:12px; margin-bottom:16px; margin-top:8px;">
        <div style="
            width:40px; height:40px; border-radius:11px;
            background: linear-gradient(135deg, rgba(99,102,241,0.18), rgba(139,92,246,0.18));
            border: 1px solid rgba(99,102,241,0.3);
            display:flex; align-items:center; justify-content:center;
            font-size:19px; flex-shrink:0;
        ">{icon}</div>
        <div>
            <div style="color:#e2e8f0; font-size:18px; font-weight:700; letter-spacing:-0.2px;">{title}</div>
            {sub}
        </div>
    </div>
    """


# ═══════════════════════════════════════════════════════════════════════════════
#  RESULT RENDERER
# ═══════════════════════════════════════════════════════════════════════════════

def render_result(result: dict):
    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
    st.markdown("---")

    # ── A. AI Analysis ────────────────────────────────────────────────────────
    st.markdown(_section_header("🧠", "AI Analysis", "Gemini classification results"), unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        content = f"""
        <div style="margin-bottom:16px;">
            <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; font-weight:600;">Request Type</div>
            {_type_badge(result['request_type'])}
        </div>
        <div style="margin-bottom:16px;">
            <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; font-weight:600;">Urgency Level</div>
            {_urgency_badge(result['urgency'])}
        </div>
        {_confidence_bar(result['confidence'])}
        """
        st.markdown(_card(content, "#334155"), unsafe_allow_html=True)

    with col2:
        reason_content = f"""
        <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:10px; font-weight:600;">Classification Reason</div>
        <div style="color:#cbd5e1; font-size:14px; line-height:1.75;">{result['reason']}</div>
        <div style="margin-top:16px; padding-top:16px; border-top:1px solid rgba(255,255,255,0.08);">
            <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; font-weight:600;">Assigned Department</div>
            <div style="color:#60a5fa; font-size:14.5px; font-weight:700;">🏢 {result['department']}</div>
        </div>
        """
        st.markdown(_card(reason_content, "#334155"), unsafe_allow_html=True)

    # Critical Escalation Warning Banner
    if result.get("urgency") == "Critical":
        st.markdown(f"""
        <div class="fp-fade-in" style="
            background: linear-gradient(135deg, #4c1d95, #2e1065);
            border: 1px solid #c084fc;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 14px;
            box-shadow: 0 6px 24px rgba(192, 132, 252, 0.3);
        ">
            <span style="font-size:26px;">🚨</span>
            <div>
                <div style="color:#f3e8ff; font-weight:800; font-size:15.5px;">Critical Escalation Triggered</div>
                <div style="color:#d8d4f5; font-size:13px; margin-top:3px; line-height:1.5;">
                    Request flagged for immediate supervisor notification, 1-hour SLA tracking, and priority escalation to <strong>{result['department']}</strong>.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Human Review Warning
    if result.get("human_review_required"):
        st.markdown(f"""
        <div class="fp-fade-in" style="
            background: linear-gradient(135deg, #450a0a, #1c0d00);
            border: 1px solid #f87171;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 14px;
        ">
            <span style="font-size:26px;">⚠️</span>
            <div>
                <div style="color:#fca5a5; font-weight:800; font-size:15.5px;">Human Review Required</div>
                <div style="color:#a8b3c4; font-size:13px; margin-top:3px; line-height:1.5;">
                    AI confidence (<strong>{result['confidence']:.0f}%</strong>) is below the threshold. This request needs manual verification before processing.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── B. Triggered Actions ───────────────────────────────────────────────────
    st.markdown(_section_header("⚡", "Triggered Actions", "Workflow steps executed by the engine"), unsafe_allow_html=True)

    actions_html = "".join(
        f'<div style="display:flex; align-items:center; gap:10px; padding:12px 4px; '
        f'border-bottom:1px solid rgba(255,255,255,0.06);">'
        f'<span style="color:#818cf8; font-size:15px;">✓</span>'
        f'<span style="color:#e2e8f0; font-size:14px;">{a}</span>'
        f'</div>'
        for a in result["actions"]
    )
    st.markdown(_card(actions_html, "#1d4ed8"), unsafe_allow_html=True)

    # ── C. Generated Outputs ──────────────────────────────────────────────────
    st.markdown(_section_header("📄", "Generated Outputs", "System-generated artifacts and notifications"), unsafe_allow_html=True)

    out_col1, out_col2 = st.columns(2)

    # Left — Draft Customer Response (from Gemini)
    with out_col1:
        draft_content = (
            '<div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:12px; font-weight:600;">'
            '✉️ Draft Customer Response'
            '</div>'
            f'<div style="color:#dbe4f3; font-size:13.5px; line-height:1.85; font-style:italic; '
            f'background:rgba(255,255,255,0.02); border-radius:10px; padding:14px;">'
            f'{result["draft_response"]}'
            '</div>'
        )
        st.markdown(_card(draft_content, "#1d4ed8"), unsafe_allow_html=True)

    # Right — Notification cards
    with out_col2:
        notif_icon_map = {
            "Routing":            "📤",
            "Supervisor Alert":   "🚨",
            "Follow-up Reminder": "⏰",
            "Human Review":       "👁️",
            "Confirmation":       "✅",
        }
        st.markdown(
            '<div class="fp-fade-in" style="background:rgba(15,23,42,0.7); border:1px solid #1d4ed855; '
            'border-left: 3px solid #1d4ed8; border-radius:14px; '
            'padding:22px; margin-bottom:16px; box-shadow: 0 4px 20px rgba(0,0,0,0.15);">'
            '<div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; '
            'margin-bottom:14px; font-weight:600;">🔔 Notifications Generated</div>',
            unsafe_allow_html=True,
        )
        for n in result["notifications"]:
            icon = notif_icon_map.get(n.notification_type, "🔔")
            st.markdown(
                f'<div style="padding:12px 0; border-bottom:1px solid rgba(255,255,255,0.06);">'
                f'<div style="display:flex; align-items:center; gap:8px; margin-bottom:5px;">'
                f'<span style="font-size:16px;">{icon}</span>'
                f'<span style="color:#94a3b8; font-size:10.5px; text-transform:uppercase; font-weight:600; letter-spacing:0.5px;">{n.notification_type}</span>'
                f'<span style="color:#475569; font-size:11px; margin-left:auto;">{n.timestamp}</span>'
                f'</div>'
                f'<div style="color:#e2e8f0; font-size:13.5px; font-weight:600; margin-bottom:3px;">{n.title}</div>'
                f'<div style="color:#94a3b8; font-size:12.5px; line-height:1.5;">{n.message}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)


    # ── D. Request Summary ────────────────────────────────────────────────────
    st.markdown(_section_header("📋", "Request Summary", "Ticket details and operational metadata"), unsafe_allow_html=True)

    priority_color = {
        "Low": "#4ade80", "Medium": "#fbbf24",
        "High": "#f87171", "Critical": "#c084fc",
    }.get(result["priority"], "#e2e8f0")

    summary_content = f"""
    <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:20px;">
        <div>
            <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; font-weight:600;">Ticket ID</div>
            <div style="color:#60a5fa; font-size:21px; font-weight:800; font-family:'JetBrains Mono', monospace;">{result['ticket_id']}</div>
        </div>
        <div>
            <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; font-weight:600;">Status</div>
            <div style="color:#e2e8f0; font-size:14.5px; font-weight:600;">{result['status']}</div>
        </div>
        <div>
            <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; font-weight:600;">Priority</div>
            <div style="color:{priority_color}; font-size:14.5px; font-weight:700;">{result['priority']}</div>
        </div>
        <div>
            <div style="color:#64748b; font-size:11px; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; font-weight:600;">Assigned Team</div>
            <div style="color:#e2e8f0; font-size:13.5px; font-weight:500;">{result['department']}</div>
        </div>
    </div>
    <div style="margin-top:16px; padding-top:16px; border-top:1px solid rgba(255,255,255,0.08);
                color:#64748b; font-size:12px; display:flex; align-items:center; gap:6px;">
        🕒 Processed at: <span style="color:#94a3b8; font-family:'JetBrains Mono', monospace;">{result['timestamp']}</span>
    </div>
    """
    st.markdown(_card(summary_content, "#7c3aed"), unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════

def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding:24px 0 14px;">
            <div style="
                width:64px; height:64px; margin:0 auto 12px; border-radius:18px;
                background: linear-gradient(135deg, #6366f1, #8b5cf6);
                display:flex; align-items:center; justify-content:center;
                box-shadow: 0 8px 24px rgba(99,102,241,0.4);
                font-size:30px;
            ">🚀</div>
            <div style="color:#e2e8f0; font-size:20px; font-weight:800; letter-spacing:-0.5px;">TeleFlow AI</div>
            <div style="color:#64748b; font-size:12px; margin-top:4px;">Telecom Request Intelligence</div>
        </div>
        <div style="height:1px; background:linear-gradient(90deg, transparent, #6366f1, transparent); margin:6px 0 22px;"></div>
        """, unsafe_allow_html=True)

        st.markdown('<div style="color:#94a3b8; font-size:11px; font-weight:700; letter-spacing:1px; margin-bottom:8px;">NAVIGATION</div>', unsafe_allow_html=True)
        nav = st.radio(
            "Navigation",
            ["🏠 Process Request", "📊 Dashboard"],
            label_visibility="collapsed",
        )

        st.markdown("""
        <div style="height:1px; background:rgba(255,255,255,0.08); margin:22px 0;"></div>
        """, unsafe_allow_html=True)

        # API key input
        st.markdown('<div style="color:#94a3b8; font-size:12px; font-weight:700; letter-spacing:1px; margin-bottom:8px;">🔑 GEMINI API KEY</div>', unsafe_allow_html=True)
        api_key = st.text_input(
            "API Key",
            type="password",
            value=os.getenv("GEMINI_API_KEY", ""),
            placeholder="Paste your Gemini API key…",
            label_visibility="collapsed",
        )
        if api_key and api_key != "your_gemini_api_key_here":
            os.environ["GEMINI_API_KEY"] = api_key
            st.markdown(
                '<div style="color:#4ade80; font-size:12px; margin-top:6px; display:flex; align-items:center; gap:6px;">'
                '<span>✓</span> API key active — using Gemini AI</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div style="color:#f59e0b; font-size:12px; margin-top:6px; display:flex; align-items:center; gap:6px;">'
                '<span>⚠</span> No API key — running in demo mode</div>',
                unsafe_allow_html=True,
            )

        st.markdown("""
        <div style="height:1px; background:rgba(255,255,255,0.08); margin:22px 0;"></div>
        """, unsafe_allow_html=True)

        # Threshold slider
        st.markdown('<div style="color:#94a3b8; font-size:12px; font-weight:700; letter-spacing:1px; margin-bottom:2px;">🎯 CONFIDENCE THRESHOLD</div>', unsafe_allow_html=True)
        threshold = st.slider(
            "Confidence Threshold (%)",
            min_value=50,
            max_value=95,
            value=int(os.getenv("CONFIDENCE_THRESHOLD", "75")),
            step=5,
            help="Requests below this confidence level will be flagged for human review.",
            label_visibility="collapsed",
        )
        os.environ["CONFIDENCE_THRESHOLD"] = str(threshold)

        st.markdown("""
        <div style="height:1px; background:rgba(255,255,255,0.08); margin:22px 0;"></div>
        """, unsafe_allow_html=True)

        # Request type legend
        st.markdown("""
        <div style="color:#94a3b8; font-size:11px; font-weight:700; letter-spacing:1px; margin-bottom:12px;">REQUEST TYPES</div>
        <div style="font-size:12.5px; color:#94a3b8; line-height:2.1;">
            <span style="color:#60a5fa;">●</span>&nbsp; Billing Issue<br/>
            <span style="color:#fb923c;">●</span>&nbsp; Technical Support<br/>
            <span style="color:#a78bfa;">●</span>&nbsp; Service Modification
        </div>
        <div style="margin-top:18px; color:#94a3b8; font-size:11px; font-weight:700; letter-spacing:1px; margin-bottom:12px;">URGENCY LEVELS</div>
        <div style="font-size:12.5px; color:#94a3b8; line-height:2.1;">
            <span style="color:#4ade80;">●</span>&nbsp; Low &nbsp;&nbsp;
            <span style="color:#fbbf24;">●</span>&nbsp; Medium<br/>
            <span style="color:#f87171;">●</span>&nbsp; High &nbsp;&nbsp;
            <span style="color:#c084fc;">●</span>&nbsp; Critical
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="margin-top:30px; text-align:center; color:#334155; font-size:11px; padding-top:16px; border-top:1px solid rgba(255,255,255,0.05);">
            TeleFlow AI v1.0 · Built with Gemini
        </div>
        """, unsafe_allow_html=True)

    return nav


# ═══════════════════════════════════════════════════════════════════════════════
#  PROCESS REQUEST PAGE
# ═══════════════════════════════════════════════════════════════════════════════

def render_process_page():
    # ── Initialise session state ──────────────────────────────────────────────
    if "request_text" not in st.session_state:
        st.session_state.request_text = ""

    # Page header
    st.markdown("""
    <div style="text-align:center; padding:20px 0 24px;">
        <div style="
            display:inline-flex; align-items:center; gap:8px; padding:6px 16px;
            background: rgba(99,102,241,0.1); border:1px solid rgba(99,102,241,0.3);
            border-radius:999px; color:#a5b4fc; font-size:12px; font-weight:600;
            margin-bottom:16px; letter-spacing:0.3px;
        ">✨ AI-Powered Workflow Automation</div>
        <h1 style="
            background: linear-gradient(135deg, #6366f1, #8b5cf6, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 40px;
            font-weight: 900;
            letter-spacing: -1.2px;
            margin-bottom: 8px;
            line-height: 1.1;
        ">TeleFlow AI</h1>
        <p style="color:#64748b; font-size:16px; margin:0;">
            Intelligent Telecom Request Processing · Powered by Gemini
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div style="color:#94a3b8; font-size:13px; font-weight:600; margin:20px 0 8px; '
        'display:flex; align-items:center; gap:8px;">📝 Customer Request</div>',
        unsafe_allow_html=True,
    )

    # ── Main text area — reads/writes session state only ─────────────────────
    customer_request = st.text_area(
        "Customer Request",
        value=st.session_state.request_text,
        height=160,
        placeholder="Type your customer request here and click Analyse & Process…",
        label_visibility="collapsed",
        key="customer_request_input",
    )
    # Keep session state in sync as user types
    st.session_state.request_text = customer_request

    # ── Process button ────────────────────────────────────────────────────────
    col_btn, col_tip = st.columns([1, 4])
    with col_btn:
        process_clicked = st.button("⚡ Analyse & Process", use_container_width=True)
    with col_tip:
        st.markdown(
            '<div style="color:#64748b; font-size:13px; padding-top:14px; display:flex; align-items:center; gap:6px;">'
            '💡 The AI will classify the request, determine urgency, and trigger the appropriate workflow.'
            '</div>',
            unsafe_allow_html=True,
        )

    if process_clicked:
        if not customer_request.strip():
            st.warning("Please type a customer request before processing.")
            return

        with st.spinner("🤖 Gemini is analysing the request…"):
            try:
                ai_result = classify_request(customer_request)
            except Exception as exc:
                st.error(f"AI classification failed: {exc}")
                return

        with st.spinner("⚙️ Workflow engine processing…"):
            try:
                threshold = int(os.getenv("CONFIDENCE_THRESHOLD", "75"))
                result = process_request(customer_request, ai_result, confidence_threshold=threshold)
            except Exception as exc:
                st.error(f"Workflow execution failed: {exc}")
                return

        st.success("✅ Request processed successfully!")
        render_result(result)

        # Store in session for reference
        if "processed_requests" not in st.session_state:
            st.session_state.processed_requests = []
        st.session_state.processed_requests.insert(0, result)


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    nav = render_sidebar()

    if "Process" in nav:
        render_process_page()
    else:
        from dashboard.dashboard import render_dashboard
        render_dashboard()


if __name__ == "__main__":
    main()