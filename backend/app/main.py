"""
MaterialMind AI - FastAPI Application Entrypoint
Run with: uvicorn app.main:app --reload --port 8000
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.db.session import init_db, SessionLocal
from app.services.material_service import seed_materials_if_empty
from app.api.routes import materials, chat, analysis, saved_analyses, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup - kept minimal and dependency-free so the app always boots.
    # Vector indexing (ChromaDB) is intentionally NOT run here: it requires
    # downloading an embedding model on first use, which can hang or fail
    # depending on network conditions (sandboxed environments, free-tier
    # hosting networks, corporate proxies, etc). Indexing instead happens
    # lazily/on-demand via POST /api/admin/reindex. The AI chat and
    # recommendation features work fully without it - keyword search and
    # rule-based scoring are the primary retrieval path; semantic search
    # is a pure enhancement layered on top, see vector_service.py.
    init_db()
    db = SessionLocal()
    try:
        inserted = seed_materials_if_empty(db)
        if inserted:
            print(f"[startup] Seeded {inserted} materials into the database.")
    finally:
        db.close()
    yield
    # Shutdown (nothing to clean up for SQLite/Chroma local files)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered material selection and engineering assistant.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(materials.router)
app.include_router(chat.router)
app.include_router(analysis.router)
app.include_router(saved_analyses.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "online",
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}
