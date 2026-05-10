"""
tools.py — All @tool-decorated functions callable by the LangGraph ReAct Agent.

Agent Tools (callable by LLM):
    1. query_second_brain   — Semantic search across uploaded PDFs & repos
    2. analyze_github_repo  — Fetch and store code context from a GitHub repo URL
    3. generate_roadmap     — Create a personalized learning/career action plan
    4. ask_gemini           — Query Google Gemini for general/current information

Utility Functions (sidebar-only, NOT agent-callable):
    5. ingest_pdf_text      — Process & store a PDF into ChromaDB (write operation)
"""
import logging
import os
import uuid
import time
from typing import Optional

import requests
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from pypdf import PdfReader

from agent.llm_setup import get_embeddings, get_or_create_collection


# ── 1. Query Second Brain ─────────────────────────────────────────────────────
@tool
def query_second_brain(query: str, n_results: int = 5) -> str:
    """
    Search the user's personal knowledge base (uploaded PDFs and GitHub repos)
    for information relevant to the query.
    Use this tool FIRST whenever the user asks a question about their own documents,
    notes, code, or any material they have uploaded.

    Args:
        query: The search query to find relevant knowledge.
        n_results: Number of relevant chunks to retrieve (default 5).

    Returns:
        A formatted string of the most relevant knowledge snippets.
    """
    try:
        embeddings = get_embeddings()
        collection = get_or_create_collection()

        if collection.count() == 0:
            return (
                "Basis pengetahuan (Knowledge Base) Anda masih kosong. "
                "Silakan unggah dokumen PDF atau masukkan link repositori GitHub terlebih dahulu "
                "melalui bagian Knowledge Base di sidebar kiri."
            )

        query_embedding = embeddings.embed_query(query)
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, collection.count()),
            include=["documents", "metadatas"],
        )

        if not results["documents"] or not results["documents"][0]:
            return "Tidak ditemukan informasi relevan di Knowledge Base untuk pertanyaan ini."

        output_parts = ["📚 **Ditemukan dari Knowledge Base Anda:**\n"]
        for i, (doc, meta) in enumerate(
            zip(results["documents"][0], results["metadatas"][0]), 1
        ):
            source = meta.get("source", "Dokumen tidak diketahui")
            # Batasi setiap chunk agar tidak meledakkan token LLM
            doc_preview = doc[:800] + ("..." if len(doc) > 800 else "")
            output_parts.append(f"**[{i}] Sumber:** `{source}`\n{doc_preview}\n")

        return "\n---\n".join(output_parts)

    except Exception as e:
        return f"Terjadi kesalahan saat mencari di Knowledge Base: {str(e)}"


# ── 2. Ingest PDF Text ────────────────────────────────────────────────────────
def ingest_pdf_text(pdf_path: str, source_name: str) -> str:
    """
    Read and store the contents of a PDF file into the Knowledge Base (ChromaDB).
    Called directly from the sidebar — NOT exposed to the LLM agent.
    Keeping this as a plain function prevents the agent from writing to the
    database without explicit user intent.

    Args:
        pdf_path: Absolute path to the PDF file to ingest.
        source_name: A human-readable label for this document (e.g., its filename).

    Returns:
        A confirmation message indicating success or failure.
    """
    try:
        reader = PdfReader(pdf_path)
        full_text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        ).strip()

        if not full_text:
            return f"PDF '{source_name}' tidak mengandung teks yang dapat diekstrak."

        # Chunk teks secara sederhana (per ~500 kata)
        words = full_text.split()
        chunk_size = 500
        chunks = [
            " ".join(words[i : i + chunk_size])
            for i in range(0, len(words), chunk_size)
        ]

        embeddings = get_embeddings()
        collection = get_or_create_collection()

        embedded_chunks = []
        valid_chunks = []
        valid_ids = []
        valid_metadatas = []

        for i, chunk in enumerate(chunks):
            try:
                emb = embeddings.embed_query(chunk)
                embedded_chunks.append(emb)
                valid_chunks.append(chunk)
                valid_ids.append(str(uuid.uuid4()))
                valid_metadatas.append({"source": source_name, "chunk_index": i})
                time.sleep(1)  # Delay per chunk untuk menghindari 429 RESOURCE_EXHAUSTED
            except Exception as e:
                if "429" in str(e) or "RESOURCE" in str(e):
                    break  # Simpan yang sudah ada, berhenti jika kena rate limit
                else:
                    raise e

        if not valid_chunks:
            return f"❌ Gagal memproses PDF '{source_name}': Quota/Rate Limit Gemini API telah habis."

        collection.add(
            ids=valid_ids,
            embeddings=embedded_chunks,
            documents=valid_chunks,
            metadatas=valid_metadatas,
        )

        msg = f"✅ Berhasil menyimpan **{len(valid_chunks)} potongan teks** dari '{source_name}' ke Knowledge Base."
        if len(valid_chunks) < len(chunks):
            msg += " (Sebagian terpotong karena API Rate Limit)."
        return msg

    except Exception as e:
        return f"❌ Gagal memproses PDF '{source_name}': {str(e)}"


# ── 3. Analyze GitHub Repository ──────────────────────────────────────────────
@tool
def analyze_github_repo(repo_url: str) -> str:
    """
    Fetch the README and a list of Python/Markdown files from a public GitHub repository
    and store the content in the Knowledge Base for future analysis.
    Use this when the user provides a GitHub repository URL they want to understand.

    Args:
        repo_url: The full URL to a public GitHub repository
                  (e.g., 'https://github.com/owner/repo').

    Returns:
        A summary of what was fetched and stored, or an error message.
    """
    try:
        repo_url = repo_url.rstrip("/")
        parts = repo_url.replace("https://github.com/", "").split("/")
        if len(parts) < 2:
            return "URL repositori tidak valid. Format yang benar: https://github.com/owner/repo"

        owner, repo = parts[0], parts[1]
        api_base = f"https://api.github.com/repos/{owner}/{repo}"

        # Fetch README
        for branch in ["main", "master"]:
            readme_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/README.md"
            readme_response = requests.get(readme_url, timeout=10)
            if readme_response.status_code == 200:
                break

        readme_content = (
            readme_response.text
            if readme_response.status_code == 200
            else "README tidak ditemukan."
        )

        # Fetch file tree
        tree_response = requests.get(
            f"{api_base}/git/trees/HEAD?recursive=1", timeout=10
        )
        stored_files = 0
        embeddings = get_embeddings()
        collection = get_or_create_collection()

        if tree_response.status_code == 200:
            files = tree_response.json().get("tree", [])
            py_md_files = [
                f for f in files
                if f.get("type") == "blob" and any(
                    f["path"].endswith(ext) for ext in [".py", ".md", ".ipynb"]
                )
            ][:10]  # Batasi 10 file untuk menghindari rate limit Gemini

            for file_info in py_md_files:
                file_url = (
                    f"https://raw.githubusercontent.com/{owner}/{repo}/HEAD/{file_info['path']}"
                )
                file_resp = requests.get(file_url, timeout=10)
                if file_resp.status_code == 200:
                    content = file_resp.text[:3000]  # Limit per file agar hemat token
                    try:
                        # Gunakan embed_query (satu-per-satu) bukan embed_documents (batch)
                        emb = embeddings.embed_query(content)
                        collection.add(
                            ids=[str(uuid.uuid4())],
                            embeddings=[emb],
                            documents=[content],
                            metadatas=[{"source": f"{repo}/{file_info['path']}", "type": "code"}],
                        )
                        stored_files += 1
                        time.sleep(1)  # Hindari rate limit Gemini
                    except Exception as file_err:
                        # Log the error and continue with remaining files
                        logging.warning(
                            "[analyze_github_repo] Skipped %s due to error: %s",
                            file_info["path"],
                            file_err,
                        )

        # Store README (jika ada)
        if readme_content and readme_content != "README tidak ditemukan.":
            try:
                emb = embeddings.embed_query(readme_content[:3000])
                collection.add(
                    ids=[str(uuid.uuid4())],
                    embeddings=[emb],
                    documents=[readme_content[:3000]],
                    metadatas=[{"source": f"{repo}/README.md", "type": "readme"}],
                )
            except Exception as readme_err:
                logging.warning("[analyze_github_repo] Failed to store README: %s", readme_err)

        return (
            f"✅ Berhasil menganalisis repositori **{owner}/{repo}**:\n"
            f"- README: tersimpan\n"
            f"- File kode (.py, .md, .ipynb): **{stored_files} file** tersimpan di Knowledge Base.\n\n"
            f"Anda sekarang bisa bertanya tentang arsitektur, fungsi, atau struktur proyek ini."
        )

    except Exception as e:
        return f"❌ Gagal menganalisis repositori: {str(e)}"


# ── 4. Generate Roadmap / Career Recommendation ───────────────────────────────
@tool
def generate_roadmap(
    topic: str,
    current_skills: Optional[str] = None,
    duration_days: int = 7,
) -> str:
    """
    Create a detailed, structured learning or career growth roadmap based on the topic.
    Call this tool when the user asks for a learning plan, roadmap, career advice,
    skill gap analysis, or project recommendations.

    Args:
        topic: The learning goal or career target (e.g., 'MLOps', 'Data Engineering').
        current_skills: Comma-separated list of skills the user already has (optional).
        duration_days: How many days the roadmap should cover (default 7).

    Returns:
        A structured, day-by-day action plan as a formatted string.
    """
    from agent.llm_setup import get_llm

    skills_context = (
        f"Skills the user already has: {current_skills}."
        if current_skills
        else "No prior skills provided."
    )

    roadmap_prompt = (
        f"Create a highly structured and detailed learning roadmap for the topic: **{topic}**.\n"
        f"{skills_context}\n"
        f"Duration: {duration_days} days.\n\n"
        "Output format:\n"
        "1. A brief summary of the topic and why it's important\n"
        "2. Prerequisites required\n"
        f"3. Daily plan (Day 1 to Day {duration_days}): each day should contain:\n"
        "   - Learning topic\n"
        "   - Recommended resources (articles, courses, documentation)\n"
        "   - Daily goal/achievement target\n"
        "4. A final project suggestion to measure understanding\n\n"
        "IMPORTANT: You MUST reply directly with the formatted Markdown in the SAME language that the user used for the topic."
    )
    try:
        llm = get_llm(temperature=0.5)
        response = llm.invoke(roadmap_prompt)
        return response.content
    except Exception as e:
        return f"❌ Gagal membuat roadmap: {str(e)}"


# ── 5. Ask Gemini (General Knowledge / Current Info Search) ──────────────────
@tool
def ask_gemini(query: str) -> str:
    """
    Use this tool AS A GENERAL INFORMATION / LATEST NEWS SEARCH.
    Ask Google Gemini 1.5 Flash to answer questions about technology, 
    code, internet, or broad knowledge that is not available in the user's Knowledge Base.
    
    Args:
        query: The full question you want to ask Gemini.
    """
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return "⚠️ Gemini API Key tidak ditemukan. Pastikan GEMINI_API_KEY sudah dikonfigurasi di sidebar."

        gemini_llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
            temperature=0.3,
        )
        response = gemini_llm.invoke(query)
        return response.content
    except Exception as e:
        err_str = str(e)
        if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str:
            return (
                "⚠️ **Gemini API Rate Limit** tercapai. "
                "Tunggu beberapa detik lalu coba pertanyaan Anda lagi."
            )
        if "401" in err_str or "API_KEY_INVALID" in err_str:
            return "🔑 **Gemini API Key tidak valid.** Periksa kembali kunci API di sidebar."
        logging.error("[ask_gemini] Unexpected error: %s", e)
        return f"❌ Gagal menghubungi Gemini: {err_str[:300]}"
