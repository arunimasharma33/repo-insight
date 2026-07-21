<div align="center">

# 🧠 Repo Insight AI

### Paste a GitHub link. Get an AI-generated architecture diagram, plain-English summary, and a chatbot that actually knows the codebase — in under a minute.

<img src="screenshots/base.png" alt="Repo Insight AI — analyzing a GitHub repository" width="880"/>

<br/>
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js_14-black?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Mistral AI](https://img.shields.io/badge/Mistral_AI-FA520F?style=for-the-badge&logo=mistralai&logoColor=white)](https://mistral.ai/)

</div>

---

## Why this exists

Every developer has opened a random repo and had no idea where to start reading. **Repo Insight AI does that first 30 minutes of exploration for you** — it clones the repo, actually indexes the code, and runs a multi-agent pipeline that produces a summary, a runtime walkthrough, an auto-generated architecture diagram of how the real components connect, and a Q&A chat grounded in the retrieved source (not the model's guesses).

## ✨ Features

| | |
|---|---|
| 🧠 **AI Summary** | Purpose, tech stack, and functionality in plain English, tuned to a beginner or advanced audience |
| 🗺️ **Auto-generated architecture diagrams** | The LLM identifies real relationships between modules (calls, imports, mounts) — rendered live as an interactive Mermaid diagram, not just a folder tree |
| 🔄 **Runtime walkthrough** | Step-by-step request/data flow through the codebase, also diagrammed |
| 💬 **Grounded Q&A** | Ask anything about the repo; answers cite the actual source files they came from (RAG over embedded code chunks) |
| ⚖️ **Repo comparison** | Side-by-side analysis + verdict table for two repositories |
| 📄 **README enhancer** | Generates an improved README for any repo, on demand |
| 🔐 **Real auth** | Email/password signup with email OTP verification, forgot-password reset, JWT session cookies, bcrypt hashing |
| 🕘 **History** | Every analysis is saved and reloads instantly — no re-processing |

## 📸 Screenshots
### AI‑Generated Summary
![Summary tab](screenshots/summary.png)

### Auto‑Generated Architecture Diagram
![Architecture diagram](screenshots/arc.png)

### Login Page
![Login page](screenshots/login.png)

### OTP Verification
![OTP page](screenshots/otp.png)

### Grounded Q&A
![Q&A chat 1](screenshots/question1.png)
![Q&A chat 2](screenshots/question2.png)

### Comparison View
![Compare 1](screenshots/compare1.png)
![Compare 2](screenshots/compare2.png)

### Saved History
![History page](screenshots/history.png)

### Walkthrough
![Walkthrough page](screenshots/walk.png)

---
## Architecture
![Architecture](screenshots/architecture.png)


## Tech stack

**Frontend** — Next.js 14 (App Router), TypeScript, Tailwind CSS, Mermaid.js
**Backend** — FastAPI, SQLAlchemy, Pydantic
**AI** — Mistral (chat + embeddings), with a local TF-IDF fallback so search works before an API key is added
**Auth** — bcrypt password hashing, email OTP verification, JWT session cookies
**Infra** — Docker, Docker Compose

## Quick start

```bash
# Backend
cd backend && cp .env.example .env   # add your MISTRAL_API_KEY
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend && cp .env.example .env.local
npm install && npm run dev
```

Visit `http://localhost:3000`. Full setup, deployment, and configuration reference: [`docs/SETUP.md`](docs/SETUP.md).

---

## How it works

1. **Ingestion** — the repo URL is parsed, metadata pulled from the GitHub API, and the repo shallow-cloned.
2. **Deterministic indexing** — the file tree is walked, languages detected, entrypoints/config/tests flagged, and a bounded set of files read into memory.
3. **Chunking + vector store** — files are chunked and embedded with `mistral-embed` for retrieval (falls back to TF-IDF if no API key is set).
4. **Multi-agent analysis, run concurrently** — summary, runtime-flow, and architecture agents each call the LLM independently and merge into one response; the architecture agent specifically asks the model to name real relationships between modules, which are then deterministically compiled into valid Mermaid syntax (so a malformed model response can never break the rendered diagram — it just falls back to a simpler structural view).
5. Every prompt instructs the model to reason only from the supplied repo content, keeping answers grounded rather than generic.

## License

Provided as-is for use and modification.
