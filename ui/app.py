import streamlit as st
import asyncio
import sys
import os
import html

# ============================================================
# 1. CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="BidPilot | Enterprise AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

# Bridge Streamlit Cloud secrets into environment variables
# (must happen BEFORE importing the agent, because ui_agent initializes the Gemini client at import time)
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
    if "SEC_USER_AGENT" in st.secrets:
        os.environ["SEC_USER_AGENT"] = st.secrets["SEC_USER_AGENT"]
except Exception:
    pass


from agent.ui_agent import run_agent_for_ui


# ============================================================
# 2. SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0


# ============================================================
# 3. CUSTOM CSS
# ============================================================

st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0B1120;
    color: #E2E8F0;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

/* HEADER */
header[data-testid="stHeader"] {
    background: transparent;
    height: 0;
}
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

h1, h2, h3 { letter-spacing: -0.5px; }

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263449;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1rem;
    padding-left: 1rem;
    padding-right: 1rem;
}

[data-testid="stSidebar"] p {
    color: #CBD5E1;
}

.sidebar-brand {
    text-align: center;
    padding-bottom: 0.5rem;
}

.sidebar-brand h1 {
    color: #60A5FA;
    font-size: 24px;
    font-weight: 800;
    margin: 0;
}

.sidebar-brand p {
    color: #64748B;
    font-size: 10px;
    letter-spacing: 2px;
    font-weight: 600;
    margin-top: 4px;
}

.sidebar-section {
    color: #64748B;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 5px;
    margin-bottom: 2px;
    text-transform: uppercase;
}

.arch-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 6px 0px;
    border-bottom: 1px solid #263449;
}
.arch-name {
    color: #CBD5E1;
    font-size: 13px;
}
.arch-desc {
    color: #64748B;
    font-size: 11px;
}

[data-testid="stSidebar"] hr {
    margin: 0.5rem 0;
    border-color: #263449;
}

/* FIX BOTTOM CHAT BACKGROUND */
[data-testid="stBottom"] > div {
    background-color: #0B1120 !important;
}
[data-testid="stBottomBlockContainer"] {
    background-color: #0B1120 !important;
    padding-bottom: 20px;
}

/* BUTTONS */
.stButton > button {
    width: 100%;
    background: #1E293B;
    color: #E2E8F0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 10px 15px;
    font-weight: 500;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #263B59;
    border-color: #3B82F6;
    color: #FFFFFF;
}

.stButton > button[kind="primary"] {
    background: #2563EB;
    border-color: #2563EB;
}

/* DASHBOARD CARDS */
.metric-card {
    background: linear-gradient(145deg, #17243A, #111C2D);
    border: 1px solid #293B54;
    border-radius: 13px;
    padding: 18px;
    min-height: 115px;
}

.metric-label {
    color: #94A3B8;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
}

.metric-value {
    color: #F8FAFC;
    font-size: 28px;
    font-weight: 800;
    margin-top: 7px;
}

.metric-description {
    color: #64748B;
    font-size: 11px;
    margin-top: 3px;
}

/* ASSISTANT CHAT BUBBLE */
[data-testid="stChatMessage"] {
    background: #131F32;
    border: 1px solid #293B54;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 15px;
    max-width: 75%;
}

[data-testid="stChatMessage"]:hover {
    border-color: #3B82F6;
}

/* Force light text inside assistant chat messages even under light theme */
[data-testid="stChatMessage"] *,
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] div {
    color: #E2E8F0 !important;
}

/* Force dark chat input area on all themes */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    background-color: #0B1120 !important;
}

[data-testid="stChatInput"],
[data-testid="stChatInput"] > div,
[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] [data-baseweb="textarea"],
[data-testid="stChatInput"] [data-baseweb="base-input"] {
    background-color: #111C2D !important;
    color: #F8FAFC !important;
    border-color: #334155 !important;
}

/* Style the Trace popover button consistently */
div[data-testid="stPopover"] button {
    background-color: #1E293B !important;
    color: #E2E8F0 !important;
    border: 1px solid #334155 !important;
}

[data-testid="stChatInput"] {
    background: #111C2D;
    border: 1px solid #334155;
    border-radius: 13px;
}

[data-testid="stChatInput"] textarea {
    color: #F8FAFC !important;
}

/* EXECUTION TRACE */
.trace-container {
    background: #0D1726;
    border: 1px solid #263B55;
    border-radius: 12px;
    padding: 15px;
    margin: 8px 0 15px 0;
}

.trace-heading {
    color: #93C5FD;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 12px;
}

.trace-entry {
    padding: 9px 11px;
    border-left: 2px solid #3B82F6;
    background: #142238;
    border-radius: 5px;
    margin-bottom: 7px;
    color: #CBD5E1;
    font-size: 12px;
    line-height: 1.6;
    overflow-wrap: anywhere;
}

.trace-entry.success { border-left-color: #22C55E; }
.trace-entry.agent { border-left-color: #A78BFA; }
.trace-entry.warning { border-left-color: #F59E0B; }

/* STATUS PILL */
.status-pill {
    display: inline-block;
    padding: 5px 10px;
    border-radius: 20px;
    background: #123526;
    border: 1px solid #166534;
    color: #4ADE80;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
}

@media (max-width: 768px) {
    .block-container { padding: 1rem; }
    .metric-card { margin-bottom: 10px; }
    [data-testid="stChatMessage"] { max-width: 100%; }
}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# 4. HELPER FUNCTIONS
# ============================================================

def classify_log(log):
    text = str(log).lower()
    if any(word in text for word in ["error", "failed", "warning", "⚠️"]):
        return "warning"
    if "✅" in str(log) or "success" in text:
        return "success"
    if "🤖" in str(log) or "agent" in text or "thinking" in text:
        return "agent"
    return ""


def render_execution_trace(logs):
    if not logs:
        st.caption("No execution logs were returned.")
        return

    st.markdown(
        """
    <div class="trace-container" style="margin-top: 0; padding: 10px;">
        <div class="trace-heading" style="margin-bottom: 5px;">⚡ TRACE</div>
    """,
        unsafe_allow_html=True,
    )

    for index, log in enumerate(logs, start=1):
        log_text = html.escape(str(log))
        style = classify_log(log)
        st.markdown(
            f"""
            <div class="trace-entry {style}">
                <span style="color:#64748B;">[{index:02d}]</span> {log_text}
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


def run_async_agent(prompt, history=None):
    return asyncio.run(run_agent_for_ui(prompt, history=history))


def render_user_message(text):
    safe_text = html.escape(str(text))
    st.markdown(
        f"""
        <div style="display: flex; justify-content: flex-end; margin-bottom: 25px; align-items: flex-start;">
            <div style="background: #1E293B; border: 1px solid #3B82F6; border-radius: 15px 15px 0 15px; padding: 15px 20px; color: #E2E8F0; max-width: 75%; font-size: 15px;">
                {safe_text}
            </div>
            <div style="margin-left: 15px; margin-top: 2px; font-size: 24px;">👤</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 5. SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown(
        """
    <div class="sidebar-brand">
        <h1>🤖 BidPilot</h1>
        <p>ENTERPRISE AI COPILOT</p>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown('<div class="sidebar-section">WORKSPACE</div>', unsafe_allow_html=True)
    st.markdown("**💬 AI Assistant**")
    st.caption("Intelligent RFP and commercial analysis")

    st.divider()

    st.markdown(
        '<div class="sidebar-section">CONNECTED ARCHITECTURE</div>',
        unsafe_allow_html=True,
    )

    architecture = [
        ("🧠", "AI Agent", "Gemini 3.5 Flash"),
        ("🔗", "Protocol", "MCP v2.x"),
        ("👥", "CRM", "JSON Database"),
        ("💰", "Pricing", "SQLite"),
        ("📚", "Knowledge Base", "ChromaDB"),
        ("⚙️", "Operations", "JSON Database"),
        ("🌐", "Market Data", "SEC / World Bank"),
    ]

    for icon, name, description in architecture:
        st.markdown(
            f"""
            <div class="arch-row">
                <span class="arch-name">{icon} {name}</span>
                <span class="arch-desc">{description}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()

    st.markdown('<div class="sidebar-section">SESSION</div>', unsafe_allow_html=True)
    st.caption(f"Queries executed: **{st.session_state.total_queries}**")

    if st.button("🗑️ Clear conversation", use_container_width=True, type="primary"):
        st.session_state.messages = []
        st.session_state.total_queries = 0
        st.rerun()

    st.markdown(
        """
        <div style="text-align:center; color:#475569; font-size:10px; padding-top:20px;">
            BIDPILOT ENTERPRISE EDITION<br>Powered by MCP Architecture
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 6. MAIN DASHBOARD HEADER
# ============================================================

header_col, status_col = st.columns([4, 1])

with header_col:
    st.markdown(
        """
        <h1 style="font-size:32px; font-weight:800; color:#F8FAFC; margin-bottom:2px;">Enterprise Intelligence</h1>
        <p style="color:#94A3B8; font-size:14px; margin-top:0;">Your intelligent assistant for RFPs, pricing, client intelligence and commercial decisions.</p>
        """,
        unsafe_allow_html=True,
    )

with status_col:
    st.markdown(
        """
        <div style="text-align:right;padding-top:15px;">
            <span class="status-pill">● SYSTEM READY</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# 7. DASHBOARD METRICS
# ============================================================

st.markdown("<br>", unsafe_allow_html=True)
metric_columns = st.columns(4)

metrics = [
    ("👥", "5,000", "CRM CLIENTS", "Enterprise client records"),
    ("📚", "150", "RAG DOCUMENTS", "Knowledge base records"),
    ("🔗", "5", "MCP SERVERS", "Connected data services"),
    ("⚡", str(st.session_state.total_queries), "QUERIES EXECUTED", "Current session"),
]

for col, metric in zip(metric_columns, metrics):
    icon, value, label, description = metric
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{icon} {label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-description">{description}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)
st.divider()

# Middle gap
st.markdown("<div style='height: 8vh;'></div>", unsafe_allow_html=True)


# ============================================================
# 8. CHAT HISTORY
# ============================================================

for message in st.session_state.messages:
    if message["role"] == "user":
        render_user_message(message["content"])
    else:
        with st.chat_message("assistant", avatar="🤖"):
            if message.get("logs"):
                col1, col2 = st.columns([8, 2])
                with col2:
                    with st.popover("⚡ Trace", use_container_width=True):
                        render_execution_trace(message["logs"])
                with col1:
                    st.markdown(message["content"])
            else:
                st.markdown(message["content"])


# ============================================================
# 9. CHAT INPUT
# ============================================================

user_input = st.chat_input(
    "Ask BidPilot to analyze a client, calculate pricing or assess risk..."
)

# ============================================================
# 10. AGENT EXECUTION
# ============================================================

if user_input:
    # Keep previous messages for context
    previous_messages = list(st.session_state.messages)

    st.session_state.messages.append({"role": "user", "content": user_input})
    render_user_message(user_input)

    with st.chat_message("assistant", avatar="🤖"):
        try:
            with st.spinner("🔄 Generating response..."):
                logs, final_answer = run_async_agent(
                    user_input, history=previous_messages
                )

            col1, col2 = st.columns([8, 2])
            with col2:
                with st.popover("⚡ Trace", use_container_width=True):
                    render_execution_trace(logs)
            with col1:
                st.markdown(final_answer)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": final_answer,
                    "logs": logs,
                }
            )
            st.session_state.total_queries += 1

        except Exception as e:
            error_message = str(e)
            st.error(
                "BidPilot encountered an execution error. Please check the agent connection and try again."
            )
            with st.expander("Technical error details"):
                st.code(error_message)
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": "I encountered an error while processing your request.",
                }
            )

    st.rerun()