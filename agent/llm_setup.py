"""
llm_setup.py — Centralized initialization for LLM, Embeddings, and ChromaDB.
Uses module-level singletons to prevent redundant re-initialization on every render.
"""
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import chromadb
from chromadb.config import Settings

load_dotenv()

# ── LLM (Groq) ────────────────────────────────────────────────────────────────
def get_llm(temperature: float = 0.3):
    """Return a configured ChatGroq instance."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not set. Please configure it in the sidebar or your .env file."
        )
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=api_key,
        temperature=0.1,       # Low temperature = more deterministic, less hallucination
        max_tokens=4096,       # Cap response length to prevent runaway outputs
        max_retries=2,         # Auto-retry on transient API failures
    )

# ── Embedding Model (Gemini) ──────────────────────────────────────────────────
def get_embeddings():
    """Return a configured Google Generative AI Embeddings instance."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. Please configure it in the sidebar or your .env file."
        )
    return GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-2",
        google_api_key=api_key,
    )

# ── ChromaDB (Local Persistent, Singleton) ────────────────────────────────────
_CHROMA_PATH = Path(__file__).parent.parent / "data" / "chromadb"
_chroma_client = None  # Optional[chromadb.PersistentClient]


def get_chroma_client() -> "chromadb.PersistentClient":
    """Return a singleton persistent ChromaDB client (reused across Streamlit reruns)."""
    global _chroma_client
    if _chroma_client is None:
        _CHROMA_PATH.mkdir(parents=True, exist_ok=True)
        _chroma_client = chromadb.PersistentClient(
            path=str(_CHROMA_PATH),
            settings=Settings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_or_create_collection(collection_name: str = "knowledge_base"):
    """Return a ChromaDB collection, creating it if it doesn't already exist."""
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )
