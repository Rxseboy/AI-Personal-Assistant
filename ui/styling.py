"""
styling.py — Injects custom CSS to make the Streamlit UI look modern and premium.
Based on a dark productivity dashboard aesthetic with glassmorphism elements.
"""
import streamlit as st

CUSTOM_CSS = """
<style>
/* ── Import Google Font ─────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* ── Global Reset ───────────────────────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── App Background ─────────────────────────────────────────────────────────── */
.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1225 50%, #0a1020 100%);
    color: #e2e8f0;
}

/* ── Hide Streamlit Default Branding ────────────────────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 1100px !important;
}

/* ── Sidebar Styling ────────────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1225 0%, #111827 100%);
    border-right: 1px solid rgba(99, 102, 241, 0.2);
}
[data-testid="stSidebar"] * { color: #cbd5e1; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #a5b4fc !important;
}

/* ── Page Header / Logo Area ────────────────────────────────────────────────── */
.app-header {
    text-align: center;
    padding: 1rem 0 0.5rem 0;
    margin-bottom: 1rem;
}
.app-header h1 {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #818cf8 0%, #a78bfa 50%, #38bdf8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.25rem;
}
.app-header p {
    color: #64748b;
    font-size: 0.9rem;
}

/* ── Card Component ─────────────────────────────────────────────────────────── */
.card {
    background: rgba(17, 24, 39, 0.8);
    border: 1px solid rgba(99, 102, 241, 0.15);
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.3);
    transition: border-color 0.2s ease;
}
.card:hover {
    border-color: rgba(99, 102, 241, 0.4);
}

/* ── Stat/Badge Cards ───────────────────────────────────────────────────────── */
.stat-card {
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 10px;
    padding: 0.85rem 1rem;
    text-align: center;
    transition: border-color 0.2s ease, background 0.2s ease;
}
.stat-card:hover {
    background: rgba(99, 102, 241, 0.12);
    border-color: rgba(99, 102, 241, 0.4);
}
.stat-card .stat-value {
    font-size: 1.6rem;
    font-weight: 700;
    color: #a5b4fc;
}
.stat-card .stat-label {
    font-size: 0.75rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* ── Chat Messages ──────────────────────────────────────────────────────────── */
[data-testid="stChatMessage"] {
    background: rgba(17, 24, 39, 0.7) !important;
    border: 1px solid rgba(99, 102, 241, 0.12) !important;
    border-radius: 12px !important;
    margin-bottom: 0.75rem !important;
    transition: border-color 0.2s ease;
}
[data-testid="stChatMessage"]:hover {
    border-color: rgba(99, 102, 241, 0.25) !important;
}

/* User messages get a subtle purple-left border accent */
[data-testid="stChatMessage"][data-testid*="user"] {
    border-left: 3px solid rgba(129, 140, 248, 0.5) !important;
}

/* ── Buttons ────────────────────────────────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    padding: 0.45rem 1.2rem !important;
    font-family: 'Inter', sans-serif !important;
    transition: opacity 0.2s ease, transform 0.1s ease, box-shadow 0.2s ease;
    width: 100%;
}
.stButton > button:hover {
    opacity: 0.9;
    transform: translateY(-1px);
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.3) !important;
}
.stButton > button:active {
    transform: translateY(0px);
}

/* ── Inputs ─────────────────────────────────────────────────────────────────── */
.stTextInput > div > div > input,
.stSelectbox > div > div,
.stTextArea textarea {
    background: rgba(17, 24, 39, 0.9) !important;
    border: 1px solid rgba(99, 102, 241, 0.25) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.stTextInput > div > div > input:focus,
.stTextArea textarea:focus {
    border-color: rgba(99, 102, 241, 0.6) !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.15) !important;
}

/* ── Chat Input ─────────────────────────────────────────────────────────────── */
[data-testid="stChatInput"] {
    background: rgba(17, 24, 39, 0.9) !important;
    border: 1px solid rgba(99, 102, 241, 0.3) !important;
    border-radius: 12px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
[data-testid="stChatInput"]:focus-within {
    border-color: rgba(99, 102, 241, 0.6) !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.12) !important;
}

/* ── File Uploader ──────────────────────────────────────────────────────────── */
[data-testid="stFileUploader"] {
    background: rgba(17, 24, 39, 0.5) !important;
    border: 2px dashed rgba(99, 102, 241, 0.3) !important;
    border-radius: 12px !important;
    transition: border-color 0.2s ease;
}
[data-testid="stFileUploader"]:hover {
    border-color: rgba(99, 102, 241, 0.5) !important;
}

/* ── Success / Info / Warning Messages ──────────────────────────────────────── */
.stSuccess { border-radius: 8px !important; }
.stInfo { border-radius: 8px !important; }
.stWarning { border-radius: 8px !important; }

/* ── Status Indicator Badge ─────────────────────────────────────────────────── */
.status-badge {
    display: inline-block;
    padding: 0.2rem 0.65rem;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.03em;
}
.badge-online {
    background: rgba(16, 185, 129, 0.15);
    color: #10b981;
    border: 1px solid rgba(16, 185, 129, 0.3);
}
.badge-offline {
    background: rgba(239, 68, 68, 0.15);
    color: #ef4444;
    border: 1px solid rgba(239, 68, 68, 0.3);
}

/* ── Divider ────────────────────────────────────────────────────────────────── */
hr {
    border: none;
    border-top: 1px solid rgba(99, 102, 241, 0.15) !important;
    margin: 1rem 0;
}

/* ── Scrollbar ──────────────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb {
    background: rgba(99, 102, 241, 0.4);
    border-radius: 10px;
}

/* ── Sidebar Section Titles ─────────────────────────────────────────────────── */
.sidebar-section-title {
    font-size: 0.75rem;
    font-weight: 700;
    color: #64748b;
    letter-spacing: 0.05em;
    margin-bottom: 0.2rem;
    margin-top: 0.5rem;
}

/* ── Expanders ──────────────────────────────────────────────────────────────── */
[data-testid="stExpander"] {
    background: rgba(17, 24, 39, 0.4) !important;
    border: 1px solid rgba(99, 102, 241, 0.15) !important;
    border-radius: 8px !important;
}

/* ── st.status() Agentic Thinking Block ─────────────────────────────────────── */
/* Override the default st.status spinner container to match dark theme */
[data-testid="stStatusWidget"] {
    background: rgba(17, 24, 39, 0.85) !important;
    border: 1px solid rgba(99, 102, 241, 0.25) !important;
    border-radius: 10px !important;
    backdrop-filter: blur(8px);
}
/* The text inside status steps */
[data-testid="stStatusWidget"] p,
[data-testid="stStatusWidget"] span {
    color: #cbd5e1 !important;
    font-size: 0.85rem !important;
}
/* Completed state: green accent */
[data-testid="stStatusWidget"][data-state="complete"] {
    border-color: rgba(16, 185, 129, 0.3) !important;
}
/* Running / in-progress state: indigo pulse accent */
[data-testid="stStatusWidget"][data-state="running"] {
    border-color: rgba(99, 102, 241, 0.4) !important;
    animation: pulse-border 2s infinite ease-in-out;
}
/* Error state */
[data-testid="stStatusWidget"][data-state="error"] {
    border-color: rgba(239, 68, 68, 0.4) !important;
}

/* ── Pulse border animation for thinking status ─────────────────────────────── */
@keyframes pulse-border {
    0%   { border-color: rgba(99, 102, 241, 0.3); box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.1); }
    50%  { border-color: rgba(129, 140, 248, 0.6); box-shadow: 0 0 8px 2px rgba(99, 102, 241, 0.15); }
    100% { border-color: rgba(99, 102, 241, 0.3); box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.1); }
}

/* ── Number inputs ──────────────────────────────────────────────────────────── */
[data-testid="stNumberInput"] input {
    background: rgba(17, 24, 39, 0.9) !important;
    border: 1px solid rgba(99, 102, 241, 0.25) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}
</style>
"""


def inject_css():
    """Call this function at the top of every Streamlit page to apply global styles."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header():
    """Render the main application header with title and subtitle."""
    st.markdown("""
    <div class="app-header">
        <h1>🧠 AI Personal Intelligence Assistant</h1>
        <p>Your Personal Productivity &amp; Career Growth Copilot for Engineers and Data Professionals</p>
    </div>
    """, unsafe_allow_html=True)


def render_card(content_html: str):
    """Wrap raw HTML content in a styled card container."""
    st.markdown(f'<div class="card">{content_html}</div>', unsafe_allow_html=True)


def render_stat(value: str, label: str) -> str:
    """Render a single stat card (for KB document count, etc.)."""
    return f"""
    <div class="stat-card">
        <div class="stat-value">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """
