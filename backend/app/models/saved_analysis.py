"""
MaterialMind AI - Saved Analysis Model
Lets users bookmark a comparison, recommendation, or report for later (Saved Analyses feature).
"""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from app.db.session import Base


class SavedAnalysis(Base):
    __tablename__ = "saved_analyses"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), nullable=False, index=True)
    analysis_type = Column(String(40), nullable=False)  # "comparison", "recommendation", "report"
    title = Column(String(200), nullable=False)
    material_names = Column(Text, nullable=True)  # JSON list, e.g. ["Aluminum 6061", "Titanium Grade 5"]
    payload = Column(Text, nullable=False)  # full JSON snapshot of the analysis result
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
