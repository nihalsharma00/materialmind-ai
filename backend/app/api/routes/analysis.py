"""
MaterialMind AI - Analysis API Routes
Covers: Product Analysis Engine, Project History, Report Generation.
"""
import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.project import Project
from app.schemas.chat import (
    ProductAnalysisRequest,
    ProductAnalysisResponse,
    RecommendedMaterial,
    ProjectResponse,
    ProjectListResponse,
    ReportGenerateRequest,
    ReportGenerateResponse,
)
from app.services.recommendation_engine import recommend_materials
from app.services.report_service import generate_report

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.post("/product", response_model=ProductAnalysisResponse)
def analyze_product(payload: ProductAnalysisRequest, db: Session = Depends(get_db)):
    result = recommend_materials(db, payload.product_description, payload.constraints)

    project = Project(
        session_id=payload.session_id,
        title=payload.product_description[:200],
        query_text=payload.product_description,
        requirements=json.dumps(result["extracted_requirements"]),
        recommended_materials=json.dumps(result["recommended_materials"]),
        analysis_summary=result["tradeoff_summary"],
        estimated_cost_summary=json.dumps(result["estimated_cost_breakdown"]),
    )
    db.add(project)
    db.commit()
    db.refresh(project)

    return ProductAnalysisResponse(
        extracted_requirements=result["extracted_requirements"],
        recommended_materials=[RecommendedMaterial(**r) for r in result["recommended_materials"]],
        alternatives_considered=result["alternatives_considered"],
        tradeoff_summary=result["tradeoff_summary"],
        estimated_cost_breakdown=result["estimated_cost_breakdown"],
        manufacturing_recommendations=result["manufacturing_recommendations"],
        project_id=project.id,
    )


@router.get("/projects", response_model=ProjectListResponse)
def list_projects(session_id: str = Query(...), db: Session = Depends(get_db)):
    projects = (
        db.query(Project)
        .filter(Project.session_id == session_id)
        .order_by(Project.created_at.desc())
        .all()
    )
    items = [ProjectResponse.model_validate(p) for p in projects]
    return ProjectListResponse(total=len(items), items=items)


@router.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectResponse.model_validate(project)


@router.delete("/projects/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(project)
    db.commit()
    return None


@router.post("/report", response_model=ReportGenerateResponse)
def create_report(payload: ReportGenerateRequest, db: Session = Depends(get_db)):
    report = generate_report(db, payload.title, payload.material_names)
    return ReportGenerateResponse(**report)
