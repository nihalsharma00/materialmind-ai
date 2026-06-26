"""
MaterialMind AI - Project History Model
Tracks every product-analysis / recommendation session a user runs,
so they can revisit past results (Project History feature).
"""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func

from app.db.session import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), nullable=False, index=True)  # anonymous client/browser id
    title = Column(String(200), nullable=False)  # e.g. "Bicycle Frame"
    query_text = Column(Text, nullable=False)  # original user prompt
    requirements = Column(Text, nullable=True)  # JSON: extracted requirements
    recommended_materials = Column(Text, nullable=True)  # JSON list of material names + scores
    analysis_summary = Column(Text, nullable=True)  # full text analysis / tradeoffs
    estimated_cost_summary = Column(Text, nullable=True)  # JSON cost breakdown

    created_at = Column(DateTime(timezone=True), server_default=func.now())
