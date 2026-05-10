# 🧠 AI Personal Assistant

> **Agentic AI Copilot for Productivity & Career Growth**

Sistem AI berbasis **Agentic RAG** (Retrieval-Augmented Generation) yang dibangun menggunakan **LangGraph, Groq, dan Gemini**. Aplikasi ini berfungsi sebagai asisten produktivitas personal yang menggabungkan fitur pencarian Knowledge Base, analisis repositori GitHub, akses informasi internet real-time, dan pembuatan roadmap karier dalam satu antarmuka chat modern.

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
|---|---|
| 💬 **Agentic Chat UX** | Chatbot cerdas dengan UI "Agentic Thinking" (visibilitas eksekusi *tool* secara real-time). |
| 📚 **Knowledge Base (RAG)** | Upload dokumen PDF dan jadikan referensi personal menggunakan ChromaDB lokal. |
| 🔬 **GitHub Repo Analyzer** | Berikan URL repositori GitHub publik, dan AI akan menganalisis strukturnya. |
| 🌐 **Real-time Web Search** | AI dapat mencari informasi terkini dari internet menggunakan Gemini. |
| 🗺️ **Career & Study Roadmap** | Hasilkan rencana belajar terstruktur berdasarkan profil (Role, Target Karier, Tech Stack). |
| 🎓 **Personality Mode** | Sesuaikan gaya komunikasi AI: Mentor (Mendalam), Formal (Profesional), atau Santai (Kasual). |

---

## 🏗️ Arsitektur Sistem

Aplikasi ini menggunakan pendekatan **ReAct (Reasoning and Acting)** via LangGraph. AI dapat merencanakan tindakan dan memanggil tool secara dinamis berdasarkan input pengguna.

```text
User Input
    │
    ▼
LangGraph ReAct Agent (Groq llama-3.3-70b-versatile)
    │
    ├─► [Tool] query_second_brain  ──► ChromaDB (Local Vector Store via Gemini Embeddings)
    ├─► [Tool] ask_gemini          ──► Internet / General Knowledge
    ├─► [Tool] analyze_github_repo ──► GitHub REST API
    └─► [Tool] generate_roadmap    ──► Custom Prompt Template
    │
    ▼
Streamlit UI (Streaming Response + Tool Status Block)
```

## ⚙️ Tech Stack

- **LLM Engine**: Groq API (`llama-3.3-70b-versatile`)
- **Embeddings & Search**: Google Gemini API (`models/gemini-embedding-2`)
- **Vector Database**: ChromaDB (Local Persistent)
- **AI Orchestration**: LangChain + LangGraph
- **Frontend**: Streamlit (with Custom CSS)
- **Document Parsing**: PyPDF

---

## 🚀 Cara Menjalankan (Local Setup)

### 1. Clone repository
```bash
git clone <url-repo-anda>
cd ai_personal_assistant
```

### 2. Buat virtual environment & install dependencies
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Setup API Keys
Buat file `.env` di dalam folder proyek:
```env
GROQ_API_KEY=your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```
> *Catatan: Anda juga dapat memasukkan API Key secara langsung melalui sidebar aplikasi jika tidak ingin menggunakan `.env`.*

### 4. Jalankan aplikasi
```bash
streamlit run app.py
```
Aplikasi akan otomatis terbuka di browser pada alamat `http://localhost:8501`.

---

## 📦 Struktur Proyek

```text
ai_personal_assistant/
├── app.py                # Entry point aplikasi Streamlit
├── requirements.txt      # Daftar dependensi Python
├── .env                  # File environment variables (API Keys)
├── README.md             # Dokumentasi proyek
├── agent/
│   ├── graph.py          # Konfigurasi LangGraph ReAct agent & Anti-hallucination rules
│   ├── llm_setup.py      # Inisialisasi ChatGroq, Gemini Embeddings, dan ChromaDB
│   └── tools.py          # Definisi fungsi tools (RAG, GitHub, Roadmap, dll)
├── ui/
│   ├── styling.py        # Kustomisasi CSS untuk UI/UX yang modern & premium
│   ├── sidebar.py        # Pengaturan profil, upload PDF, dan API Keys
│   └── views/
│       └── chat.py       # Antarmuka utama chat dengan fitur streaming & agent status
└── data/                 # Folder otomatis untuk menyimpan data ChromaDB lokal
```

---

## 💡 Contoh Penggunaan

**1. Tanya Dokumen (RAG):**
> *"Ringkaskan insight utama dari dokumen PDF Sesi 1 yang baru saja saya upload."*

**2. Coding & Repository Analysis:**
> *"Tolong jelaskan struktur file dan teknologi yang digunakan pada repositori ini: https://github.com/username/repo"*

**3. Career & Roadmap Generator:**
> *"Buatkan saya roadmap belajar MLOps selama 7 hari. Saya saat ini adalah Data Analyst yang ingin menjadi AI Engineer."*

**4. Pencarian Informasi Terkini:**
> *"Apa saja update terbaru di dunia Artificial Intelligence minggu ini?"*

---

## 🛡️ Keamanan & Optimasi
- **State Management**: Koneksi ke database (ChromaDB) diimplementasikan menggunakan pattern Singleton untuk mencegah *memory leak* dan *lag* pada saat antarmuka dirender ulang.
- **Anti-Hallucination Guardrails**: Prompt sistem dikonfigurasi secara ketat agar AI tidak mengarang jawaban (*halusinasi*) jika data tidak ditemukan di Knowledge Base pribadi.
- **Rate Limit Handling**: Dilengkapi pengamanan jumlah eksekusi *tool* dan pesan error otomatis yang ramah pengguna apabila API mengalami *rate limit* (HTTP 429).
