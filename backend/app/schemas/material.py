"""
MaterialMind AI - Material Schemas
Pydantic models for API request/response validation around materials.
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict


class MaterialBase(BaseModel):
    name: str
    category: str
    subcategory: Optional[str] = None
    formula: Optional[str] = None
    composition: Optional[Dict[str, Any]] = None

    melting_point_c: Optional[float] = None
    boiling_point_c: Optional[float] = None
    thermal_conductivity_w_mk: Optional[float] = None
    electrical_conductivity_ms_m: Optional[float] = None

    density_g_cm3: Optional[float] = None
    elastic_modulus_gpa: Optional[float] = None
    tensile_strength_mpa: Optional[float] = None
    yield_strength_mpa: Optional[float] = None
    hardness_value: Optional[float] = None
    hardness_scale: Optional[str] = None

    corrosion_resistance_score: Optional[float] = None
    sustainability_score: Optional[float] = None
    machinability_score: Optional[float] = None
    weldability_score: Optional[float] = None
    recyclability_score: Optional[float] = None

    cost_usd_per_kg: Optional[float] = None
    cost_tier: Optional[str] = None

    common_processes: Optional[List[str]] = None
    typical_applications: Optional[List[str]] = None

    description: Optional[str] = None
    tradeoffs: Optional[Dict[str, List[str]]] = None


class MaterialCreate(MaterialBase):
    pass


class MaterialUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None
    formula: Optional[str] = None
    composition: Optional[Dict[str, Any]] = None
    melting_point_c: Optional[float] = None
    boiling_point_c: Optional[float] = None
    thermal_conductivity_w_mk: Optional[float] = None
    electrical_conductivity_ms_m: Optional[float] = None
    density_g_cm3: Optional[float] = None
    elastic_modulus_gpa: Optional[float] = None
    tensile_strength_mpa: Optional[float] = None
    yield_strength_mpa: Optional[float] = None
    hardness_value: Optional[float] = None
    hardness_scale: Optional[str] = None
    corrosion_resistance_score: Optional[float] = None
    sustainability_score: Optional[float] = None
    machinability_score: Optional[float] = None
    weldability_score: Optional[float] = None
    recyclability_score: Optional[float] = None
    cost_usd_per_kg: Optional[float] = None
    cost_tier: Optional[str] = None
    common_processes: Optional[List[str]] = None
    typical_applications: Optional[List[str]] = None
    description: Optional[str] = None
    tradeoffs: Optional[Dict[str, List[str]]] = None


class MaterialResponse(MaterialBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class MaterialListResponse(BaseModel):
    total: int
    items: List[MaterialResponse]


class MaterialCompareRequest(BaseModel):
    material_names: List[str]


class MaterialCompareMetric(BaseModel):
    key: str
    label: str
    unit: Optional[str] = None
    values: Dict[str, Optional[float]]
    best_material: Optional[str] = None  # name of material with the "best" value for this metric
    higher_is_better: bool = True


class MaterialCompareResponse(BaseModel):
    materials: List[MaterialResponse]
    metrics: List[MaterialCompareMetric]
    narrative: str


class MaterialFilterRequest(BaseModel):
    category: Optional[str] = None
    min_tensile_strength: Optional[float] = None
    max_density: Optional[float] = None
    min_corrosion_resistance: Optional[float] = None
    min_sustainability: Optional[float] = None
    max_cost_per_kg: Optional[float] = None
    min_elastic_modulus: Optional[float] = None
    search_text: Optional[str] = None
