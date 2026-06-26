"""
MaterialMind AI - Saved Analyses API Routes
"""
import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.saved_analysis import SavedAnalysis
from app.schemas.chat import (
    SavedAnalysisCreate,
    SavedAnalysisResponse,
    SavedAnalysisListResponse,
)

router = APIRouter(prefix="/api/saved", tags=["saved-analyses"])


@router.post("", response_model=SavedAnalysisResponse, status_code=201)
def save_analysis(payload: SavedAnalysisCreate, db: Session = Depends(get_db)):
    record = SavedAnalysis(
        session_id=payload.session_id,
        analysis_type=payload.analysis_type,
        title=payload.title,
        material_names=json.dumps(payload.material_names) if payload.material_names else None,
        payload=json.dumps(payload.payload),
        notes=payload.notes,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return SavedAnalysisResponse.model_validate(record)


@router.get("", response_model=SavedAnalysisListResponse)
def list_saved_analyses(session_id: str = Query(...), db: Session = Depends(get_db)):
    records = (
        db.query(SavedAnalysis)
        .filter(SavedAnalysis.session_id == session_id)
        .order_by(SavedAnalysis.created_at.desc())
        .all()
    )
    items = [SavedAnalysisResponse.model_validate(r) for r in records]
    return SavedAnalysisListResponse(total=len(items), items=items)


@router.get("/{analysis_id}", response_model=SavedAnalysisResponse)
def get_saved_analysis(analysis_id: int, db: Session = Depends(get_db)):
    record = db.query(SavedAnalysis).filter(SavedAnalysis.id == analysis_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Saved analysis not found")
    return SavedAnalysisResponse.model_validate(record)


@router.delete("/{analysis_id}", status_code=204)
def delete_saved_analysis(analysis_id: int, db: Session = Depends(get_db)):
    record = db.query(SavedAnalysis).filter(SavedAnalysis.id == analysis_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Saved analysis not found")
    db.delete(record)
    db.commit()
    return None
