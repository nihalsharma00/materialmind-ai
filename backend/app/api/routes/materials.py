"""
MaterialMind AI - Materials API Routes
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.material import Material
from app.schemas.material import (
    MaterialResponse,
    MaterialListResponse,
    MaterialCreate,
    MaterialUpdate,
    MaterialCompareRequest,
    MaterialCompareResponse,
    MaterialFilterRequest,
)
from app.services import material_service

router = APIRouter(prefix="/api/materials", tags=["materials"])


@router.get("", response_model=MaterialListResponse)
def list_materials(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    if category:
        materials = db.query(Material).filter(Material.category.ilike(category)).order_by(Material.name).all()
    else:
        materials = material_service.get_all_materials(db)
    items = [MaterialResponse.model_validate(material_service.material_to_dict(m)) for m in materials]
    return MaterialListResponse(total=len(items), items=items)


@router.get("/categories", response_model=List[str])
def list_categories(db: Session = Depends(get_db)):
    return material_service.get_categories(db)


@router.get("/search", response_model=MaterialListResponse)
def search_materials(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    results = material_service.search_materials(db, q)
    items = [MaterialResponse.model_validate(material_service.material_to_dict(m)) for m in results]
    return MaterialListResponse(total=len(items), items=items)


@router.post("/filter", response_model=MaterialListResponse)
def filter_materials(filters: MaterialFilterRequest, db: Session = Depends(get_db)):
    results = material_service.filter_materials(db, filters)
    items = [MaterialResponse.model_validate(material_service.material_to_dict(m)) for m in results]
    return MaterialListResponse(total=len(items), items=items)


@router.post("/compare", response_model=MaterialCompareResponse)
def compare_materials(payload: MaterialCompareRequest, db: Session = Depends(get_db)):
    if len(payload.material_names) < 2:
        raise HTTPException(status_code=400, detail="Provide at least two material names to compare.")

    materials = []
    not_found = []
    for name in payload.material_names:
        m = material_service.get_material_by_name(db, name)
        if m:
            materials.append(m)
        else:
            not_found.append(name)

    if not_found:
        raise HTTPException(status_code=404, detail=f"Materials not found: {', '.join(not_found)}")

    return material_service.build_comparison(materials)


@router.get("/{material_id}", response_model=MaterialResponse)
def get_material(material_id: int, db: Session = Depends(get_db)):
    material = material_service.get_material_by_id(db, material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    return MaterialResponse.model_validate(material_service.material_to_dict(material))


@router.post("", response_model=MaterialResponse, status_code=201)
def create_material(payload: MaterialCreate, db: Session = Depends(get_db)):
    import json

    existing = db.query(Material).filter(Material.name.ilike(payload.name)).first()
    if existing:
        raise HTTPException(status_code=409, detail="A material with this name already exists.")

    material = Material(
        name=payload.name,
        category=payload.category,
        subcategory=payload.subcategory,
        formula=payload.formula,
        composition=json.dumps(payload.composition) if payload.composition is not None else None,
        melting_point_c=payload.melting_point_c,
        boiling_point_c=payload.boiling_point_c,
        thermal_conductivity_w_mk=payload.thermal_conductivity_w_mk,
        electrical_conductivity_ms_m=payload.electrical_conductivity_ms_m,
        density_g_cm3=payload.density_g_cm3,
        elastic_modulus_gpa=payload.elastic_modulus_gpa,
        tensile_strength_mpa=payload.tensile_strength_mpa,
        yield_strength_mpa=payload.yield_strength_mpa,
        hardness_value=payload.hardness_value,
        hardness_scale=payload.hardness_scale,
        corrosion_resistance_score=payload.corrosion_resistance_score,
        sustainability_score=payload.sustainability_score,
        machinability_score=payload.machinability_score,
        weldability_score=payload.weldability_score,
        recyclability_score=payload.recyclability_score,
        cost_usd_per_kg=payload.cost_usd_per_kg,
        cost_tier=payload.cost_tier,
        common_processes=json.dumps(payload.common_processes) if payload.common_processes is not None else None,
        typical_applications=json.dumps(payload.typical_applications) if payload.typical_applications is not None else None,
        description=payload.description,
        tradeoffs=json.dumps(payload.tradeoffs) if payload.tradeoffs is not None else None,
    )
    db.add(material)
    db.commit()
    db.refresh(material)
    return MaterialResponse.model_validate(material_service.material_to_dict(material))


@router.put("/{material_id}", response_model=MaterialResponse)
def update_material(material_id: int, payload: MaterialUpdate, db: Session = Depends(get_db)):
    import json

    material = material_service.get_material_by_id(db, material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")

    update_data = payload.model_dump(exclude_unset=True)
    json_fields = {"composition", "common_processes", "typical_applications", "tradeoffs"}

    for key, value in update_data.items():
        if key in json_fields and value is not None:
            setattr(material, key, json.dumps(value))
        else:
            setattr(material, key, value)

    db.commit()
    db.refresh(material)
    return MaterialResponse.model_validate(material_service.material_to_dict(material))


@router.delete("/{material_id}", status_code=204)
def delete_material(material_id: int, db: Session = Depends(get_db)):
    material = material_service.get_material_by_id(db, material_id)
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    db.delete(material)
    db.commit()
    return None
