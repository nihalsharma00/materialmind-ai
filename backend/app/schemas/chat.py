"""
MaterialMind AI - Chat, Analysis, Project & Saved Analysis Schemas
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict


# ---------------- CHAT ----------------

class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    session_id: str
    history: Optional[List[ChatMessage]] = None
    conversation_id: Optional[int] = None  # if omitted, a new conversation is created


class ChatResponse(BaseModel):
    reply: str
    referenced_materials: List[str] = []
    suggested_actions: List[str] = []
    intent: Optional[str] = None
    conversation_id: int


# ---------------- PRODUCT ANALYSIS ----------------

class ProductAnalysisRequest(BaseModel):
    product_description: str
    session_id: str
    constraints: Optional[Dict[str, Any]] = None  # e.g. {"max_cost_per_kg": 10, "outdoor_use": true}


class RecommendedMaterial(BaseModel):
    name: str
    fit_score: float  # 0-100
    rationale: str
    estimated_cost_usd_per_kg: Optional[float] = None


class ProductAnalysisResponse(BaseModel):
    extracted_requirements: Dict[str, Any]
    recommended_materials: List[RecommendedMaterial]
    alternatives_considered: List[str]
    tradeoff_summary: str
    estimated_cost_breakdown: Dict[str, Any]
    manufacturing_recommendations: List[str]
    project_id: Optional[int] = None


# ---------------- PROJECTS (HISTORY) ----------------

class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    session_id: str
    title: str
    query_text: str
    requirements: Optional[str] = None
    recommended_materials: Optional[str] = None
    analysis_summary: Optional[str] = None
    estimated_cost_summary: Optional[str] = None
    created_at: Any


class ProjectListResponse(BaseModel):
    total: int
    items: List[ProjectResponse]


# ---------------- SAVED ANALYSES ----------------

class SavedAnalysisCreate(BaseModel):
    session_id: str
    analysis_type: str
    title: str
    material_names: Optional[List[str]] = None
    payload: Dict[str, Any]
    notes: Optional[str] = None


class SavedAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    session_id: str
    analysis_type: str
    title: str
    material_names: Optional[str] = None
    payload: str
    notes: Optional[str] = None
    created_at: Any


class SavedAnalysisListResponse(BaseModel):
    total: int
    items: List[SavedAnalysisResponse]


# ---------------- REPORTS ----------------

class ReportGenerateRequest(BaseModel):
    title: str
    material_names: List[str]
    include_chat_context: Optional[str] = None
    session_id: str


class ReportGenerateResponse(BaseModel):
    title: str
    generated_at: str
    sections: List[Dict[str, Any]]
    materials: List[str]
