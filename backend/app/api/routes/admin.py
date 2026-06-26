"""
MaterialMind AI - Admin API Routes
Exposes maintenance operations that are optional enhancements (not required
for the core app to function), such as (re)building the semantic search
vector index. Kept separate from startup so a slow/unavailable embedding
model download can never prevent the API from booting.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.material_service import get_all_materials
from app.services.vector_service import index_materials

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/reindex")
def reindex_vector_store(db: Session = Depends(get_db)):
    """Rebuilds the ChromaDB semantic search index from current material
    records. Safe to call multiple times. Returns indexed=0 with a message
    if the vector store/embedding model is unavailable, rather than erroring,
    since semantic search is an enhancement on top of keyword search."""
    materials = get_all_materials(db)
    indexed = index_materials(materials)
    if indexed:
        return {"status": "ok", "indexed": indexed}
    return {
        "status": "unavailable",
        "indexed": 0,
        "message": "Vector store indexing did not complete. Semantic search is "
                    "disabled but keyword search and all other features remain fully functional.",
    }
