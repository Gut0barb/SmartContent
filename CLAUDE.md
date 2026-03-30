# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Verdi Content Orchestrator** — an AI-powered content generation platform for Brazilian environmental education. It automates multi-format content creation (blog articles, Instagram reels/carousels, LinkedIn posts, NotebookLM dashboards) using specialist AI agents via Google Gemini.

## Running the Project

**Backend (FastAPI on port 8000):**
```bash
cd verdi-orchestrator/backend
source venv/bin/activate
python main.py
```

**Frontend (static files, port 3500):**
```bash
cd verdi-orchestrator
python -m http.server 3500
```

**First-time setup:**
```bash
cd verdi-orchestrator/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set GEMINI_API_KEY in .env
```

## Manual Test Scripts

Located in `verdi-orchestrator/backend/`:
- `test_gemini.py` — Gemini API connectivity
- `test_notebooklm_service.py` — Dashboard generation
- `test_orchestrator.py` — Full pipeline
- `list_models.py` — List available Gemini models

Run with: `python verdi-orchestrator/backend/<test_file>.py`

## Architecture

**Frontend:** Vanilla JS (`main.js`, `index.html`, `style.css`) — no build step. JSZip handles client-side ZIP assembly. Communicates with backend via REST + Server-Sent Events for streaming progress.

**Backend:** FastAPI entry point at `backend/main.py`. Services in `backend/services/`:
- `gemini_service.py` — text/script/social content generation
- `imagen_service.py` — image generation with multi-model fallback (Gemini 3.1 Flash → 2.5 Flash → 3 Pro)
- `notebooklm_service.py` — study guides and Mermaid mind maps
- `brand_service.py` — brand config CRUD + Gemini Vision style analysis
- `heygen_service.py` — optional video generation
- `nanobanana_service.py` — fallback image provider (Pollinations AI)

**Key pipeline:** `POST /api/orchestrate` returns an SSE stream. Parallel image generation uses `ThreadPoolExecutor`. No database — file-based storage under `backend/history/` and `backend/brands/`.

**CORS:** Configured for `localhost` ports 3500, 8080, 8088, 8500.

## Environment Variables

From `backend/.env.example`:
- `GEMINI_API_KEY` — required
- `NANOBANANA_API_KEY` — optional fallback images
- `AUTH0_DOMAIN` / `AUTH0_API_AUDIENCE` — optional, not yet enforced

## Brand System

Two built-in brands (`verdi_educacao` green, `inteligencia_verdi` blue) stored in `backend/brands/`. Custom brands are created via the UI and persisted as JSON + asset folders. Brand tokens (colors, typography, visual descriptions) are injected into all Gemini prompts.

## Content Products

`artigos`, `reels_roteiro`, `carrossel_instagram`, `post_instagram`, `post_linkedin`, `video_aula`, `youtube_metadata` — all generated in Brazilian Portuguese.

## Agent/Skills System

`.agent/` contains an "Antigravity Kit" — 20 specialist agent personas, 36 skills, and 11 slash-command workflows. See `.agent/ARCHITECTURE.md` for the full design.
