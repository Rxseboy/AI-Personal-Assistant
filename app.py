"""
app.py — Main Streamlit entry point for the AI Personal Intelligence Assistant.
"""
import os
import uuid
import streamlit as st
from dotenv import load_dotenv

# Load .env variables first (before any Streamlit components render)
load_dotenv()

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Personal Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com",
        "About": (
            "# AI Personal Assistant\n"
            "Personal Productivity & Career Growth Copilot for Engineers and Data Professionals.\n\n"
            "Powered by **Groq API** (LLM) and **Google Gemini API** (Embeddings & Web Search)."
        ),
    },
)

# ── Import UI Modules ──────────────────────────────────────────────────────────
from ui.styling import inject_css
from ui.sidebar import render_sidebar
from ui.views.chat import render_chat_view

# ── Apply Global Styles ────────────────────────────────────────────────────────
inject_css()

# ── Sync API Keys from session → environment ───────────────────────────────────
# Must happen BEFORE any component that reads os.getenv() renders
if st.session_state.get("groq_key"):
    os.environ["GROQ_API_KEY"] = st.session_state["groq_key"]
if st.session_state.get("gemini_key"):
    os.environ["GEMINI_API_KEY"] = st.session_state["gemini_key"]

# ── Ensure session defaults ────────────────────────────────────────────────────
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = str(uuid.uuid4())

# ── Sidebar (returns selected personality and user profile) ────────────────────
personality, user_profile = render_sidebar()

# ── Minimal Page Header ────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; margin-bottom: 2rem;">
    <h1 style="font-size:2rem; font-weight:800; margin-bottom:0;
               background: linear-gradient(135deg, #818cf8 0%, #a78bfa 50%, #38bdf8 100%);
               -webkit-background-clip: text; -webkit-text-fill-color: transparent;
               background-clip: text;">
        🧠 AI Personal Assistant
    </h1>
    <p style="color:#64748b; font-size:1rem; margin-top:0.25rem;">
        Your dedicated intelligence partner — Knowledge Base · Internet · Career
    </p>
</div>
""", unsafe_allow_html=True)

# ── Validate API Keys before rendering main content ────────────────────────────
groq_ok = bool(os.getenv("GROQ_API_KEY"))
gemini_ok = bool(os.getenv("GEMINI_API_KEY"))

if not groq_ok or not gemini_ok:
    missing = []
    if not groq_ok:
        missing.append("**Groq API Key**")
    if not gemini_ok:
        missing.append("**Gemini API Key**")

    st.markdown(f"""
    <div style="background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.25);
                border-radius:12px;padding:1.5rem 2rem;margin: 1rem 0; text-align:center;">
        <div style="font-size:2rem;margin-bottom:0.5rem;">🔑</div>
        <h3 style="color:#fca5a5;margin:0 0 0.5rem;">API Key Diperlukan</h3>
        <p style="color:#94a3b8;margin:0;">
            Harap masukkan {" dan ".join(missing)} di bagian
            <strong style="color:#a5b4fc;">🔑 API Keys</strong> pada sidebar kiri.
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ── Main Chat View ─────────────────────────────────────────────────────────────
render_chat_view(personality, user_profile)
