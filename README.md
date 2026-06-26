# MaterialMind AI

AI-powered material selection and engineering assistant. Ask about products, compare materials, view engineering properties, get manufacturing recommendations — all running on a 100% free stack (no paid APIs, no credit card required anywhere).

## Tech Stack

- **Frontend:** React 18 + Vite + Tailwind CSS + React Router + Recharts
- **Backend:** FastAPI (Python)
- **Database:** SQLite (file-based, zero infra)
- **Vector Search:** ChromaDB (optional semantic search layer, see note below)
- **AI:** Ollama + Llama 3 (local LLM, free, no API key) with a rule-based fallback so the app works even without Ollama installed
- **Hosting:** Vercel (frontend) + Render free tier (backend)

## Project Structure

```
materialmind-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI entrypoint
│   │   ├── core/config.py          # settings
│   │   ├── db/session.py           # SQLAlchemy engine/session
│   │   ├── models/                 # Material, Project, SavedAnalysis ORM models
│   │   ├── schemas/                # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── material_service.py        # CRUD, search, filter, compare engine
│   │   │   ├── recommendation_engine.py   # rule-based requirement extraction + scoring
│   │   │   ├── ai_service.py              # Ollama chat + RAG grounding + fallback
│   │   │   ├── vector_service.py          # ChromaDB semantic search (optional)
│   │   │   └── report_service.py          # engineering report generator
│   │   ├── api/routes/             # materials, chat, analysis, saved_analyses, admin
│   │   └── data/
│   │       ├── generate_seed.py    # regenerates materials_seed.json
│   │       └── materials_seed.json # 27 curated materials, auto-loaded on first boot
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── pages/                  # ChatPage, ProductAnalysisPage, ComparePage,
│   │   │                           # DatabasePage, SearchPage, MaterialDetailPage,
│   │   │                           # HistoryPage, SavedPage
│   │   ├── components/             # layout, materials, chat, charts, ui
│   │   ├── context/                # ThemeContext (dark mode), SessionContext
│   │   ├── api/client.js           # axios wrapper for every backend endpoint
│   │   └── utils/format.js
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── vercel.json
└── render.yaml
```

## Local Setup

### Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

The database is created and seeded automatically on first boot (27 materials across metals, polymers, composites, ceramics, and natural materials). API docs available at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Visit `http://localhost:5173`. The Vite dev server proxies `/api/*` to `http://localhost:8000` automatically (see `vite.config.js`), so no CORS configuration is needed locally.

### Optional: Enable the local LLM (Ollama)

The AI Chat feature works out of the box using a deterministic, database-grounded fallback responder. To get full LLM-powered conversational answers:

```bash
# Install Ollama: https://ollama.com (free, no account needed)
ollama pull llama3
ollama serve   # usually runs automatically after install
```

The backend auto-detects whether Ollama is reachable at `http://localhost:11434` (configurable via `OLLAMA_BASE_URL` in `.env`) and falls back gracefully if not.

### Note on ChromaDB / semantic search

ChromaDB's default embedding function downloads a small ONNX model from the internet on first use. This is treated as a pure **enhancement**, never a dependency — it never runs at startup and never blocks any request. Keyword search (used everywhere by default) always works regardless. To opt in to semantic search, call `POST /api/admin/reindex` once the backend is running; if the download fails or times out (15s) in your network environment, the endpoint returns `{"status": "unavailable"}` and the app continues working normally.

## Deployment (Free Tier)

### Backend → Render

1. Push this repo to GitHub.
2. In Render, create a new Web Service from the repo, or use the included `render.yaml` (Render will detect it automatically via "New + Blueprint").
3. Set `ALLOWED_ORIGINS` to your deployed Vercel URL once you have it.

### Frontend → Vercel

1. Import the repo in Vercel, set the root directory to `frontend/`.
2. Set environment variable `VITE_API_BASE_URL` to your Render backend URL + `/api` (e.g. `https://materialmind-ai-backend.onrender.com/api`).
3. Deploy — `vercel.json` is already configured for Vite + SPA routing.

## Feature Coverage

| # | Feature | Implementation |
|---|---|---|
| 1 | AI Chat | `/api/chat` — Ollama + RAG grounding from material DB, rule-based fallback |
| 2 | Material Recommendation Engine | `/api/analysis/product` — keyword-driven requirement extraction + weighted scoring |
| 3 | Material Comparison Engine | `/api/materials/compare` — metric table + auto-generated tradeoff narrative |
| 4 | Product Analysis Engine | Same as #2, includes alternatives considered |
| 5 | Cost Comparison | Included in compare + analysis responses, cost-tier badges throughout UI |
| 6 | Sustainability Analysis | `sustainability_score` field, filterable, shown in ScoreBar component |
| 7 | Material Search | `/api/materials/search` — name/formula/description/application text search |
| 8 | Material Filtering | `/api/materials/filter` — 7 numeric/categorical filter dimensions |
| 9 | Material Property Dashboard | `MaterialDetailPage` — full property breakdown per material |
| 10 | Charts and Graphs | Recharts radar chart + selectable bar chart on Compare page |
| 11 | Material Database | 27 seeded materials, `DatabasePage` with category filters |
| 12 | Engineering Report Generation | `/api/analysis/report` — structured multi-section report |
| 13 | Project History | `/api/analysis/projects` — auto-saved on every product analysis |
| 14 | Saved Analyses | `/api/saved` — bookmark comparisons/recommendations |
| 15 | Responsive Design | Tailwind responsive grid/flex throughout, mobile sidebar drawer |
| 16 | Dark Mode | `ThemeContext` with `localStorage` persistence, `class` strategy |

## Cost

Every component above runs entirely free with no credit card requirement: SQLite is a local file, ChromaDB runs embedded, Ollama is a local binary, Render's web service free tier and Vercel's hobby tier both require no payment method.
