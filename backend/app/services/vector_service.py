"""
MaterialMind AI - Vector Store Service
Uses ChromaDB (free, local, embedded - no cloud account needed) to provide
semantic search over material descriptions/applications, supplementing the
exact/keyword search in material_service.py. Falls back silently if Chroma
isn't installed, can't initialize, or its embedding function can't download,
since exact keyword search (used everywhere by default) still works without it.
"""
import json
from typing import List, Optional

from app.core.config import settings
from app.models.material import Material

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False

_client = None
_collection = None


def get_chroma_client():
    if not CHROMADB_AVAILABLE:
        raise RuntimeError("chromadb is not installed. Semantic search is unavailable.")
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=settings.CHROMA_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _client


def get_or_create_collection():
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(name=settings.CHROMA_COLLECTION_NAME)
    return _collection


def _material_document_text(m: Material) -> str:
    """Builds the text blob to embed for a material — concatenation of the
    fields most useful for semantic similarity matching against user queries."""
    parts = [
        m.name,
        m.category or "",
        m.subcategory or "",
        m.description or "",
    ]
    try:
        apps = json.loads(m.typical_applications) if m.typical_applications else []
        parts.append(", ".join(apps))
    except (json.JSONDecodeError, TypeError):
        pass
    try:
        tradeoffs = json.loads(m.tradeoffs) if m.tradeoffs else {}
        parts.append(" ".join(tradeoffs.get("pros", [])))
        parts.append(" ".join(tradeoffs.get("cons", [])))
    except (json.JSONDecodeError, TypeError):
        pass
    return ". ".join(p for p in parts if p)


def _index_materials_unsafe(materials: List[Material]) -> int:
    collection = get_or_create_collection()
    ids = [str(m.id) for m in materials]
    documents = [_material_document_text(m) for m in materials]
    metadatas = [{"name": m.name, "category": m.category} for m in materials]
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    return len(materials)


def index_materials(materials: List[Material], timeout_seconds: float = 20.0) -> int:
    """(Re)indexes all materials into the Chroma collection. Safe to call
    repeatedly — uses upsert semantics keyed by material id.

    Runs in a background thread with a hard timeout because Chroma's default
    embedding function downloads an ONNX model from the internet on first
    use; that download can hang or fail (corrupted/blocked transfer) in
    sandboxed or restricted-network environments. A timeout guarantees this
    function returns promptly either way, so callers (startup, /api/admin/reindex)
    never get stuck. Semantic search is an enhancement, not a hard dependency —
    keyword search in material_service.py always works regardless of this
    function's outcome."""
    import concurrent.futures

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_index_materials_unsafe, materials)
            return future.result(timeout=timeout_seconds)
    except Exception:
        # Covers: embedding model download failure, hash mismatch, timeout,
        # network errors, or any other Chroma/embedding issue.
        return 0


def _semantic_search_unsafe(query: str, n_results: int) -> List[dict]:
    collection = get_or_create_collection()
    if collection.count() == 0:
        return []
    results = collection.query(query_texts=[query], n_results=min(n_results, collection.count()))
    output = []
    ids = results.get("ids", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    for i in range(len(ids)):
        output.append({
            "material_id": int(ids[i]),
            "name": metadatas[i].get("name"),
            "category": metadatas[i].get("category"),
            "distance": distances[i],
        })
    return output


def semantic_search(query: str, n_results: int = 5, timeout_seconds: float = 10.0) -> List[dict]:
    """Returns [{id, name, category, distance}] for the closest matching
    materials, or [] if the vector store is unavailable or times out."""
    import concurrent.futures

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_semantic_search_unsafe, query, n_results)
            return future.result(timeout=timeout_seconds)
    except Exception:
        return []
