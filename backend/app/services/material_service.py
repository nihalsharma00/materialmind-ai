"""
MaterialMind AI - Material Service
Handles seeding, querying, filtering, searching, and comparing materials.
This is the core "Material Database" + "Comparison Engine" logic layer.
"""
import json
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.material import Material
from app.schemas.material import (
    MaterialFilterRequest,
    MaterialCompareMetric,
    MaterialCompareResponse,
)
from app.core.config import settings


# Metric definitions used by the comparison engine.
# higher_is_better=False means a LOWER value is the more desirable property
# (e.g. cost, density for weight-sensitive applications).
COMPARISON_METRICS = [
    {"key": "density_g_cm3", "label": "Density", "unit": "g/cm³", "higher_is_better": False},
    {"key": "tensile_strength_mpa", "label": "Tensile Strength", "unit": "MPa", "higher_is_better": True},
    {"key": "yield_strength_mpa", "label": "Yield Strength", "unit": "MPa", "higher_is_better": True},
    {"key": "elastic_modulus_gpa", "label": "Elastic Modulus (Stiffness)", "unit": "GPa", "higher_is_better": True},
    {"key": "hardness_value", "label": "Hardness", "unit": None, "higher_is_better": True},
    {"key": "melting_point_c", "label": "Melting Point", "unit": "°C", "higher_is_better": True},
    {"key": "thermal_conductivity_w_mk", "label": "Thermal Conductivity", "unit": "W/(m·K)", "higher_is_better": True},
    {"key": "electrical_conductivity_ms_m", "label": "Electrical Conductivity", "unit": "MS/m", "higher_is_better": True},
    {"key": "corrosion_resistance_score", "label": "Corrosion Resistance", "unit": "/10", "higher_is_better": True},
    {"key": "sustainability_score", "label": "Sustainability", "unit": "/10", "higher_is_better": True},
    {"key": "machinability_score", "label": "Machinability", "unit": "/10", "higher_is_better": True},
    {"key": "weldability_score", "label": "Weldability", "unit": "/10", "higher_is_better": True},
    {"key": "recyclability_score", "label": "Recyclability", "unit": "/10", "higher_is_better": True},
    {"key": "cost_usd_per_kg", "label": "Cost", "unit": "USD/kg", "higher_is_better": False},
]


def _parse_json_field(value: Optional[str]):
    if value is None:
        return None
    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        return None


def material_to_dict(material: Material) -> dict:
    """Convert ORM material to a plain dict with JSON text fields parsed."""
    return {
        "id": material.id,
        "name": material.name,
        "category": material.category,
        "subcategory": material.subcategory,
        "formula": material.formula,
        "composition": _parse_json_field(material.composition),
        "melting_point_c": material.melting_point_c,
        "boiling_point_c": material.boiling_point_c,
        "thermal_conductivity_w_mk": material.thermal_conductivity_w_mk,
        "electrical_conductivity_ms_m": material.electrical_conductivity_ms_m,
        "density_g_cm3": material.density_g_cm3,
        "elastic_modulus_gpa": material.elastic_modulus_gpa,
        "tensile_strength_mpa": material.tensile_strength_mpa,
        "yield_strength_mpa": material.yield_strength_mpa,
        "hardness_value": material.hardness_value,
        "hardness_scale": material.hardness_scale,
        "corrosion_resistance_score": material.corrosion_resistance_score,
        "sustainability_score": material.sustainability_score,
        "machinability_score": material.machinability_score,
        "weldability_score": material.weldability_score,
        "recyclability_score": material.recyclability_score,
        "cost_usd_per_kg": material.cost_usd_per_kg,
        "cost_tier": material.cost_tier,
        "common_processes": _parse_json_field(material.common_processes),
        "typical_applications": _parse_json_field(material.typical_applications),
        "description": material.description,
        "tradeoffs": _parse_json_field(material.tradeoffs),
    }


def seed_materials_if_empty(db: Session) -> int:
    """Load materials_seed.json into the DB if the materials table is empty.
    Returns number of materials inserted (0 if already seeded)."""
    existing_count = db.query(Material).count()
    if existing_count > 0:
        return 0

    with open(settings.MATERIALS_SEED_FILE, "r") as f:
        materials_data = json.load(f)

    inserted = 0
    for m in materials_data:
        material = Material(
            name=m["name"],
            category=m["category"],
            subcategory=m.get("subcategory"),
            formula=m.get("formula"),
            composition=json.dumps(m.get("composition")) if m.get("composition") is not None else None,
            melting_point_c=m.get("melting_point_c"),
            boiling_point_c=m.get("boiling_point_c"),
            thermal_conductivity_w_mk=m.get("thermal_conductivity_w_mk"),
            electrical_conductivity_ms_m=m.get("electrical_conductivity_ms_m"),
            density_g_cm3=m.get("density_g_cm3"),
            elastic_modulus_gpa=m.get("elastic_modulus_gpa"),
            tensile_strength_mpa=m.get("tensile_strength_mpa"),
            yield_strength_mpa=m.get("yield_strength_mpa"),
            hardness_value=m.get("hardness_value"),
            hardness_scale=m.get("hardness_scale"),
            corrosion_resistance_score=m.get("corrosion_resistance_score"),
            sustainability_score=m.get("sustainability_score"),
            machinability_score=m.get("machinability_score"),
            weldability_score=m.get("weldability_score"),
            recyclability_score=m.get("recyclability_score"),
            cost_usd_per_kg=m.get("cost_usd_per_kg"),
            cost_tier=m.get("cost_tier"),
            common_processes=json.dumps(m.get("common_processes")) if m.get("common_processes") is not None else None,
            typical_applications=json.dumps(m.get("typical_applications")) if m.get("typical_applications") is not None else None,
            description=m.get("description"),
            tradeoffs=json.dumps(m.get("tradeoffs")) if m.get("tradeoffs") is not None else None,
        )
        db.add(material)
        inserted += 1

    db.commit()
    return inserted


def get_all_materials(db: Session) -> List[Material]:
    return db.query(Material).order_by(Material.name).all()


def get_material_by_id(db: Session, material_id: int) -> Optional[Material]:
    return db.query(Material).filter(Material.id == material_id).first()


def get_material_by_name(db: Session, name: str) -> Optional[Material]:
    """Case-insensitive exact-ish lookup, falls back to partial match."""
    exact = db.query(Material).filter(Material.name.ilike(name)).first()
    if exact:
        return exact
    return db.query(Material).filter(Material.name.ilike(f"%{name}%")).first()


def get_categories(db: Session) -> List[str]:
    rows = db.query(Material.category).distinct().all()
    return sorted([r[0] for r in rows])


def search_materials(db: Session, query: str) -> List[Material]:
    """Full-text-ish search across name, category, subcategory, formula, description, applications."""
    pattern = f"%{query}%"
    return (
        db.query(Material)
        .filter(
            or_(
                Material.name.ilike(pattern),
                Material.category.ilike(pattern),
                Material.subcategory.ilike(pattern),
                Material.formula.ilike(pattern),
                Material.description.ilike(pattern),
                Material.typical_applications.ilike(pattern),
            )
        )
        .order_by(Material.name)
        .all()
    )


def filter_materials(db: Session, filters: MaterialFilterRequest) -> List[Material]:
    q = db.query(Material)

    if filters.category:
        q = q.filter(Material.category.ilike(filters.category))
    if filters.min_tensile_strength is not None:
        q = q.filter(Material.tensile_strength_mpa >= filters.min_tensile_strength)
    if filters.max_density is not None:
        q = q.filter(Material.density_g_cm3 <= filters.max_density)
    if filters.min_corrosion_resistance is not None:
        q = q.filter(Material.corrosion_resistance_score >= filters.min_corrosion_resistance)
    if filters.min_sustainability is not None:
        q = q.filter(Material.sustainability_score >= filters.min_sustainability)
    if filters.max_cost_per_kg is not None:
        q = q.filter(Material.cost_usd_per_kg <= filters.max_cost_per_kg)
    if filters.min_elastic_modulus is not None:
        q = q.filter(Material.elastic_modulus_gpa >= filters.min_elastic_modulus)
    if filters.search_text:
        pattern = f"%{filters.search_text}%"
        q = q.filter(
            or_(
                Material.name.ilike(pattern),
                Material.description.ilike(pattern),
            )
        )

    return q.order_by(Material.name).all()


def build_comparison(materials: List[Material]) -> MaterialCompareResponse:
    """Builds the metric-by-metric comparison table + a narrative summary."""
    from app.schemas.material import MaterialResponse

    metrics: List[MaterialCompareMetric] = []

    for metric_def in COMPARISON_METRICS:
        key = metric_def["key"]
        values = {}
        for m in materials:
            values[m.name] = getattr(m, key, None)

        non_null_values = {k: v for k, v in values.items() if v is not None}
        best_material = None
        if non_null_values:
            if metric_def["higher_is_better"]:
                best_material = max(non_null_values, key=non_null_values.get)
            else:
                best_material = min(non_null_values, key=non_null_values.get)

        metrics.append(
            MaterialCompareMetric(
                key=key,
                label=metric_def["label"],
                unit=metric_def["unit"],
                values=values,
                best_material=best_material,
                higher_is_better=metric_def["higher_is_better"],
            )
        )

    narrative = _build_comparison_narrative(materials, metrics)

    return MaterialCompareResponse(
        materials=[MaterialResponse.model_validate(material_to_dict(m)) for m in materials],
        metrics=metrics,
        narrative=narrative,
    )


def _build_comparison_narrative(materials: List[Material], metrics: List[MaterialCompareMetric]) -> str:
    """Generates a rule-based natural-language tradeoff summary (no LLM required)."""
    if len(materials) < 2:
        return "Select at least two materials to generate a comparison narrative."

    names = [m.name for m in materials]
    lines = [f"Comparing {', '.join(names)}:"]

    # Strength-to-weight analysis
    strength_to_weight = {}
    for m in materials:
        if m.tensile_strength_mpa and m.density_g_cm3:
            strength_to_weight[m.name] = m.tensile_strength_mpa / m.density_g_cm3
    if strength_to_weight:
        best_stw = max(strength_to_weight, key=strength_to_weight.get)
        lines.append(
            f"{best_stw} has the best strength-to-weight ratio among the compared materials "
            f"(~{strength_to_weight[best_stw]:.0f} MPa per g/cm³), making it favorable for "
            f"weight-sensitive structural applications."
        )

    # Cost analysis
    costs = {m.name: m.cost_usd_per_kg for m in materials if m.cost_usd_per_kg is not None}
    if costs:
        cheapest = min(costs, key=costs.get)
        priciest = max(costs, key=costs.get)
        if cheapest != priciest:
            ratio = costs[priciest] / costs[cheapest] if costs[cheapest] else None
            ratio_str = f" (~{ratio:.1f}x more expensive)" if ratio else ""
            lines.append(
                f"{cheapest} is the most cost-effective option at ${costs[cheapest]:.2f}/kg, "
                f"while {priciest} costs ${costs[priciest]:.2f}/kg{ratio_str}."
            )

    # Corrosion resistance
    corrosion = {m.name: m.corrosion_resistance_score for m in materials if m.corrosion_resistance_score is not None}
    if corrosion:
        best_corr = max(corrosion, key=corrosion.get)
        worst_corr = min(corrosion, key=corrosion.get)
        if best_corr != worst_corr:
            lines.append(
                f"{best_corr} offers superior corrosion resistance compared to {worst_corr}, "
                f"making it preferable in marine, chemical, or outdoor environments."
            )

    # Sustainability
    sustain = {m.name: m.sustainability_score for m in materials if m.sustainability_score is not None}
    if sustain:
        best_sus = max(sustain, key=sustain.get)
        lines.append(f"{best_sus} scores highest on sustainability among the options compared.")

    # Manufacturing difficulty (machinability)
    machinability = {m.name: m.machinability_score for m in materials if m.machinability_score is not None}
    if machinability:
        easiest = max(machinability, key=machinability.get)
        hardest = min(machinability, key=machinability.get)
        if easiest != hardest:
            lines.append(
                f"{easiest} is easier and cheaper to manufacture/machine, whereas {hardest} "
                f"requires more specialized tooling and process control, increasing production cost and lead time."
            )

    return " ".join(lines)
