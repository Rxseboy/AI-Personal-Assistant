"""
chat.py — The main Chat Copilot view.
Renders conversation history and handles agent invocations with:
  - native st.status() agentic "thinking" block
  - streaming response rendered BELOW the (collapsed) status
  - full tool execution visibility (start + finish steps)
"""
import uuid
from typing import List, Optional, Tuple

import streamlit as st

from agent.graph import build_agent, get_agent_config


# ── Tool Display Config ────────────────────────────────────────────────────────
TOOL_DISPLAY = {
    "query_second_brain": {
        "icon": "📚",
        "label": "Mencari di Knowledge Base",
        "done_label": "Knowledge Base ditemukan",
    },
    "ask_gemini": {
        "icon": "🌐",
        "label": "Mencari informasi terkini via Gemini",
        "done_label": "Informasi internet diterima",
    },
    "analyze_github_repo": {
        "icon": "🔬",
        "label": "Menganalisis repositori GitHub",
        "done_label": "Analisis GitHub selesai",
    },
    "generate_roadmap": {
        "icon": "🗺️",
        "label": "Membuat roadmap belajar",
        "done_label": "Roadmap selesai dibuat",
    },
}


def _get_tool_info(tool_name: str) -> Tuple[str, str, str]:
    """Return (icon, running_label, done_label) for a given tool name."""
    info = TOOL_DISPLAY.get(
        tool_name,
        {
            "icon": "⚙️",
            "label": f"Menggunakan alat: {tool_name}",
            "done_label": f"{tool_name} selesai",
        },
    )
    return info["icon"], info["label"], info["done_label"]


def _extract_text(content) -> str:
    """
    Safely extract text from a message content field.
    LangChain messages can return content as a string OR a list of dicts.
    """
    if not content:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )
    return str(content)


def render_chat_view(personality: str, user_profile: dict = None):
    """
    Render the AI Copilot chat interface with agentic thinking UX.

    Visual flow for each response:
      1. st.status() opens → "🧠 Sedang berpikir..."
      2. Tool call steps shown inside status (⚙️ start → ✅ done)
      3. Final AI response streams INSIDE the status (live text)
      4. Status collapses → label = "✅ Selesai — <tool summary>"
      5. Clean final response rendered BELOW collapsed status

    Args:
        personality: Selected personality key from sidebar.
        user_profile: Dict containing 'role', 'target', 'stack'.
    """

    # ── Session State Init ─────────────────────────────────────────────────
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    if "thread_id" not in st.session_state:
        st.session_state["thread_id"] = str(uuid.uuid4())

    profile_hash = str(user_profile) if user_profile else ""

    # Rebuild agent only when personality or profile actually changes
    if (
        "agent" not in st.session_state
        or st.session_state.get("current_personality") != personality
        or st.session_state.get("current_profile_hash") != profile_hash
    ):
        st.session_state["agent"] = build_agent(personality, user_profile)
        st.session_state["current_personality"] = personality
        st.session_state["current_profile_hash"] = profile_hash

    agent = st.session_state["agent"]
    config = get_agent_config(st.session_state["thread_id"])

    # ── Header Stats ───────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    with col1:
        kb_count = 0
        try:
            from agent.llm_setup import get_or_create_collection
            kb_count = get_or_create_collection().count()
        except Exception:
            pass
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{kb_count}</div>
            <div class="stat-label">KB Chunks</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        msg_count = len(st.session_state["messages"])
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{msg_count}</div>
            <div class="stat-label">Messages</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        personality_icons = {"🎓 Mentor": "🎓", "💼 Formal": "💼", "😊 Santai": "😊"}
        p_icon = personality_icons.get(personality, "🤖")
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{p_icon}</div>
            <div class="stat-label">{personality.split(" ", 1)[-1]} Mode</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Welcome Screen ─────────────────────────────────────────────────────
    if not st.session_state["messages"]:
        st.markdown("""
        <div class="card">
            <h3 style="color:#a5b4fc; margin-top:0;">👋 Halo! Saya AI Personal Assistant Anda.</h3>
            <p style="color:#94a3b8; margin-bottom:0.75rem;">
                Terhubung dengan <strong style="color:#a5b4fc">Knowledge Base</strong> pribadi
                dan <strong style="color:#a5b4fc">Internet</strong> (via Gemini).
                Coba salah satu pertanyaan di bawah, atau ketik langsung!
            </p>
        </div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        quick_actions = {
            c1: [
                (
                    "📄 Ringkaskan dokumen Knowledge Base saya",
                    "Tolong buatkan ringkasan dari dokumen terbaru yang saya upload di Knowledge Base.",
                ),
                (
                    "💻 Jelaskan kode di repo GitHub saya",
                    "Tolong jelaskan struktur atau file kode dari repositori GitHub yang baru saja saya berikan.",
                ),
            ],
            c2: [
                (
                    "🗺️ Buatkan roadmap belajar AI selama 7 hari",
                    "Buatkan saya roadmap belajar AI Engineering selama 7 hari, sesuaikan dengan profil saya.",
                ),
                (
                    "🌐 Apa update teknologi AI terbaru?",
                    "Coba cari informasi (via Gemini), apa berita atau update teknologi AI terbaru minggu ini?",
                ),
            ],
        }
        for col, actions in quick_actions.items():
            with col:
                for label, prompt_text in actions:
                    if st.button(label, use_container_width=True):
                        st.session_state["pending_prompt"] = prompt_text
                        st.rerun()

    # ── Render Chat History ────────────────────────────────────────────────
    for message in st.session_state["messages"]:
        avatar = "🧑‍💻" if message["role"] == "user" else "🧠"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    # ── Resolve pending prompt ─────────────────────────────────────────────
    prompt = st.chat_input(
        "Tanyakan apa saja tentang dokumen, karier, internet, atau proyek Anda..."
    )
    if not prompt and st.session_state.get("pending_prompt"):
        prompt = st.session_state.pop("pending_prompt")

    # ── Process & Stream AI Response ───────────────────────────────────────
    if not prompt:
        return

    # Show user message immediately
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)
    st.session_state["messages"].append({"role": "user", "content": prompt})

    with st.chat_message("assistant", avatar="🧠"):
        full_response = ""
        tool_steps = []   # type: List[str]
        response_generating = False

        try:
            # ── Phase 1: Agentic Status Block (tool steps + live stream) ──
            with st.status("🧠 Sedang berpikir...", expanded=True) as status:
                # Live-stream placeholder sits INSIDE the status.
                # This keeps the visual order correct:
                #   [status block with steps + live text]
                #   [clean final response rendered below after collapse]
                live_placeholder = st.empty()

                for msg, _ in agent.stream(
                    {"messages": [{"role": "user", "content": prompt}]},
                    config,
                    stream_mode="messages",
                ):
                    msg_type = getattr(msg, "type", "")

                    # ── AI message (full or streaming chunk) ──────────────
                    if msg_type in ("ai", "AIMessageChunk"):
                        tool_calls = getattr(msg, "tool_calls", None)

                        # Tool call announced (agent decided to use a tool)
                        if tool_calls:
                            for tc in tool_calls:
                                t_name = tc.get("name", "unknown")
                                t_icon, t_label, _ = _get_tool_info(t_name)
                                st.write(f"{t_icon} **{t_label}...**")

                        # Final AI text response (no tool_calls on this message)
                        chunk_text = _extract_text(msg.content)
                        if chunk_text and not tool_calls:
                            if not response_generating:
                                # First token of final response
                                response_generating = True
                                st.write("🧠 **Merespons...**")
                            full_response += chunk_text
                            live_placeholder.markdown(full_response + "▌")

                    # ── Tool result message ────────────────────────────────
                    elif msg_type in ("tool", "ToolMessage"):
                        t_name = getattr(msg, "name", "unknown")
                        t_icon, _, t_done = _get_tool_info(t_name)
                        st.write(f"✅ {t_icon} **{t_done}**")
                        tool_steps.append(f"{t_icon} {t_done}")

                # Clear live placeholder before status collapses
                live_placeholder.empty()

                # Collapse status with summary label
                if tool_steps:
                    summary = " · ".join(tool_steps)
                    status.update(
                        label=f"✅ Selesai — {summary}",
                        state="complete",
                        expanded=False,
                    )
                else:
                    status.update(
                        label="✅ Jawaban siap",
                        state="complete",
                        expanded=False,
                    )

            # ── Phase 2: Clean final response BELOW collapsed status ───────
            # This is the definitive, cursor-free rendering of the answer.
            if full_response:
                st.markdown(full_response)
            else:
                st.warning("Tidak ada respons yang diterima dari model.")

        except Exception as e:
            err_str = str(e)
            err_type = type(e).__name__
            if "429" in err_str or "rate" in err_str.lower() or "quota" in err_str.lower():
                full_response = (
                    "⚠️ **API Rate Limit Tercapai**\n\n"
                    "Server AI sedang sibuk. Silakan tunggu 30 detik lalu coba lagi.\n\n"
                    f"_Detail: `{err_type}`_"
                )
            elif "401" in err_str or "api key" in err_str.lower() or "invalid" in err_str.lower():
                full_response = (
                    "🔑 **API Key Tidak Valid atau Belum Dikonfigurasi**\n\n"
                    "Pastikan Groq API Key dan Gemini API Key sudah benar di sidebar **🔑 API Keys**.\n\n"
                    f"_Detail: `{err_type}`_"
                )
            elif "timeout" in err_str.lower() or "timed out" in err_str.lower():
                full_response = (
                    "⏱️ **Request Timeout**\n\n"
                    "Koneksi ke server AI terlalu lama. Coba lagi sebentar.\n\n"
                    f"_Detail: `{err_type}`_"
                )
            else:
                full_response = (
                    f"❌ **Terjadi Kesalahan** (`{err_type}`)\n\n"
                    f"```\n{err_str[:400]}\n```\n\n"
                    "Coba ulangi pertanyaan atau periksa konfigurasi di sidebar."
                )
            st.markdown(full_response)

    # Save final response to session history
    if full_response:
        st.session_state["messages"].append(
            {"role": "assistant", "content": full_response}
        )
