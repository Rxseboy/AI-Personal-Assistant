"""
sidebar.py — Renders the left sidebar with navigation, API config, profile, and tools.
"""
import os
import tempfile
import streamlit as st

from agent.tools import ingest_pdf_text, analyze_github_repo


def render_sidebar():
    """Render all sidebar components and return the selected settings."""
    with st.sidebar:
        # ── Logo / Branding ────────────────────────────────────────────────
        st.markdown("""
        <div style="text-align:center; padding: 1rem 0 1.5rem 0;">
            <div style="font-size: 2.5rem; margin-bottom: 0.25rem;">🧠</div>
            <div style="font-size: 1.1rem; font-weight: 700;
                        background: linear-gradient(135deg, #818cf8, #a78bfa);
                        -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
                AI Personal Assistant
            </div>
            <div style="font-size: 0.7rem; color: #475569; margin-top: 0.15rem;">
                Powered by Groq + Gemini
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<hr style="margin: 0 0 1.2rem 0;">', unsafe_allow_html=True)

        if st.button("📝 New Chat", key="new_chat", use_container_width=True, type="primary"):
            st.session_state["messages"] = []
            import uuid
            st.session_state["thread_id"] = str(uuid.uuid4())
            st.rerun()

        st.markdown('<br>', unsafe_allow_html=True)

        # ── My Profile ─────────────────────────────────────────────────────
        st.markdown('<p class="sidebar-section-title">👤 MY PROFILE</p>', unsafe_allow_html=True)
        with st.expander("Update Profile", expanded=False):
            role = st.text_input(
                "Role Saat Ini",
                value=st.session_state.get("profile_role", "Mahasiswa / Data Science Enthusiast"),
                placeholder="Data Analyst",
            )
            target = st.text_input(
                "Target Karier",
                value=st.session_state.get("profile_target", "Data Scientist / AI Engineer"),
                placeholder="Data Engineer",
            )
            stack = st.text_input(
                "Tech Stack",
                value=st.session_state.get("profile_stack", "Python, SQL, Pandas, Scikit-learn, Machine Learning"),
                placeholder="Python, SQL",
            )

            if st.button("Simpan Profil", key="save_profile"):
                st.session_state["profile_role"] = role
                st.session_state["profile_target"] = target
                st.session_state["profile_stack"] = stack
                st.toast("✅ Profil berhasil disimpan! AI kini lebih personal.", icon="✅")

        user_profile = {
            "role": st.session_state.get("profile_role", "Mahasiswa / Data Science Enthusiast"),
            "target": st.session_state.get("profile_target", "Data Scientist / AI Engineer"),
            "stack": st.session_state.get("profile_stack", "Python, SQL, Pandas, Scikit-learn, Machine Learning"),
        }

        # ── Personality Mode ───────────────────────────────────────────────
        st.markdown(
            '<p class="sidebar-section-title" style="margin-top:1rem;">🎭 PERSONALITY</p>',
            unsafe_allow_html=True,
        )
        personality = st.selectbox(
            label="Personality",
            options=["🎓 Mentor", "💼 Formal", "😊 Santai"],
            index=0,
            key="personality_mode",
            label_visibility="collapsed",
        )

        st.markdown('<hr style="margin: 1.2rem 0;">', unsafe_allow_html=True)

        # ── Knowledge Base ─────────────────────────────────────────────────
        st.markdown('<p class="sidebar-section-title">📚 KNOWLEDGE BASE</p>', unsafe_allow_html=True)

        # Import once here to avoid redundant calls
        try:
            from agent.llm_setup import get_or_create_collection, get_chroma_client
            count = get_or_create_collection().count()
            st.markdown(f"""
            <div style="background:rgba(99,102,241,0.08); border:1px solid rgba(99,102,241,0.2);
                        border-radius:8px; padding:0.5rem; text-align:center; margin-bottom: 0.8rem;">
                <span style="font-size:1.1rem;font-weight:700;color:#a5b4fc;">{count}</span>
                <span style="font-size:0.7rem;color:#64748b;margin-left:5px;">Chunks Tersimpan</span>
            </div>
            """, unsafe_allow_html=True)

            if st.button("🗑️ Reset Knowledge Base", use_container_width=True):
                try:
                    client = get_chroma_client()
                    client.delete_collection("knowledge_base")
                    st.toast("✅ Knowledge Base berhasil dihapus!", icon="✅")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal mereset: {e}")
        except Exception:
            st.caption("⚠️ Knowledge Base belum terhubung.")

        with st.expander("📤 Upload PDF Document"):
            uploaded_files = st.file_uploader(
                "Pilih file PDF",
                type=["pdf"],
                accept_multiple_files=True,
            )
            if uploaded_files and st.button("⚙️ Proses PDF"):
                with st.spinner("Memproses dan mengindeks PDF..."):
                    for uploaded_file in uploaded_files:
                        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
                            tmp.write(uploaded_file.read())
                            tmp_path = tmp.name
                        try:
                            result = ingest_pdf_text(
                                pdf_path=tmp_path, source_name=uploaded_file.name
                            )
                            icon = "✅" if "✅" in result else "❌"
                            st.toast(result[:100], icon=icon)
                        except Exception as e:
                            st.error(f"Gagal memproses {uploaded_file.name}: {e}")
                        finally:
                            try:
                                os.unlink(tmp_path)
                            except OSError:
                                pass

        with st.expander("🔗 Fetch GitHub Repo"):
            repo_url = st.text_input(
                "GitHub URL",
                placeholder="https://github.com/owner/repo",
            )
            if repo_url and st.button("🔬 Analyze Repo"):
                with st.spinner("Mengunduh dan mengindeks repo..."):
                    try:
                        result = analyze_github_repo.invoke({"repo_url": repo_url})
                        icon = "✅" if "✅" in result else "❌"
                        st.toast(result[:150], icon=icon)
                    except Exception as e:
                        st.error(f"Gagal menganalisis repo: {e}")

        st.markdown('<hr style="margin: 1.2rem 0;">', unsafe_allow_html=True)

        # ── Roadmap Generator ──────────────────────────────────────────────
        st.markdown('<p class="sidebar-section-title">🗺️ ROADMAP GENERATOR</p>', unsafe_allow_html=True)
        with st.expander("Buat Rencana Karier"):
            roadmap_topic = st.text_input("Topik/Target", placeholder="MLOps Engineer")
            duration = st.number_input("Durasi (Hari)", min_value=3, max_value=30, value=7)
            if st.button("Generate di Chat"):
                if roadmap_topic:
                    prompt = (
                        f"Tolong buatkan saya roadmap belajar untuk menjadi {roadmap_topic} "
                        f"selama {duration} hari. Gunakan profil saya jika ada."
                    )
                    # Use pending_prompt for consistency with quick actions
                    st.session_state["pending_prompt"] = prompt
                    st.rerun()
                else:
                    st.warning("Masukkan topik/target terlebih dahulu.")

        st.markdown('<br>', unsafe_allow_html=True)

        # ── API Configuration ──────────────────────────────────────────────
        with st.expander("🔑 API Keys", expanded=False):
            groq_key = st.text_input(
                "Groq API Key",
                type="password",
                value=st.session_state.get("groq_key", ""),
                placeholder="gsk_...",
            )
            gemini_key = st.text_input(
                "Gemini API Key",
                type="password",
                value=st.session_state.get("gemini_key", ""),
                placeholder="AIza...",
            )
            if st.button("💾 Save Keys"):
                if groq_key:
                    st.session_state["groq_key"] = groq_key
                    os.environ["GROQ_API_KEY"] = groq_key
                if gemini_key:
                    st.session_state["gemini_key"] = gemini_key
                    os.environ["GEMINI_API_KEY"] = gemini_key
                st.toast("✅ API Keys tersimpan!", icon="✅")

        # ── Footer ─────────────────────────────────────────────────────────
        st.markdown("""
        <div style="text-align:center; margin-top:2rem;">
            <p style="font-size:0.65rem;color:#334155;">
                AI Personal Assistant · Powered by Groq + Gemini
            </p>
        </div>
        """, unsafe_allow_html=True)

    return personality, user_profile
