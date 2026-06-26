"""
MaterialMind AI - Recommendation Engine
Rule-based (zero-cost, deterministic) engine that:
  1. Extracts engineering requirements from a free-text product description.
  2. Scores every material in the DB against those requirements.
  3. Produces ranked recommendations with rationale, alternatives, and a
     cost estimate.

This engine works WITHOUT any AI model so the app is fully functional even
if Ollama is not running. The AI chat service can optionally use this
engine's output as grounding context before/after calling the LLM.
"""
import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.material import Material
from app.services.material_service import get_all_materials, material_to_dict

# Keyword -> requirement signal mapping. Each tuple is
# (regex patterns, requirement_key, requirement_value)
KEYWORD_RULES = [
    # Weight sensitivity
    (["lightweight", "light weight", "light-weight", "low weight", "minimize weight", "weight savings"],
     "weight_sensitive", True),
    (["aerospace", "aircraft", "drone", "bicycle", "bike frame", "racing"],
     "weight_sensitive", True),

    # Strength
    (["high strength", "load bearing", "load-bearing", "structural", "heavy duty", "heavy-duty", "withstand impact", "impact resistant"],
     "high_strength", True),

    # Corrosion / environment
    (["marine", "underwater", "saltwater", "salt water", "ocean", "boat", "ship"],
     "marine_environment", True),
    (["outdoor", "weather", "weatherproof", "rain", "humid", "humidity"],
     "outdoor_use", True),
    (["corrosion", "rust", "chemical resistant", "chemical-resistant", "acid", "caustic"],
     "corrosion_resistant", True),

    # Temperature
    (["high temperature", "high-temperature", "heat resistant", "heat-resistant", "engine", "exhaust", "furnace", "oven"],
     "high_temperature", True),
    (["cryogenic", "freezing", "cold environment", "low temperature"],
     "low_temperature", True),

    # Cost sensitivity
    (["cheap", "low cost", "low-cost", "budget", "inexpensive", "affordable", "mass produced", "mass-produced", "high volume", "high-volume"],
     "cost_sensitive", True),
    (["premium", "high-end", "no expense", "best possible", "top tier", "top-tier"],
     "premium_grade", True),

    # Sustainability
    (["sustainable", "eco-friendly", "eco friendly", "recyclable", "green", "environmentally friendly", "biodegradable"],
     "sustainability_priority", True),

    # Electrical / thermal
    (["electrical conductor", "conductive", "electronics", "wiring", "circuit"],
     "electrically_conductive", True),
    (["insulator", "non-conductive", "electrical insulation"],
     "electrically_insulating", True),
    (["heat sink", "thermal conductivity", "dissipate heat", "cooling"],
     "thermally_conductive", True),

    # Flexibility / toughness
    (["flexible", "elastic", "bendable", "rubber-like", "soft"],
     "flexible", True),
    (["brittle resistant", "shock resistant", "shock-resistant", "drop resistant", "drop-resistant", "tough"],
     "impact_tough", True),

    # Aesthetics / biocompat
    (["medical", "implant", "surgical", "biocompatible", "body-safe"],
     "biocompatible", True),
    (["food safe", "food-safe", "kitchen", "cookware"],
     "food_safe", True),
    (["transparent", "clear", "see-through", "window", "lens"],
     "transparent", True),
    (["decorative", "aesthetic", "appearance", "finish", "jewelry"],
     "aesthetic_priority", True),

    # Manufacturing
    (["3d print", "3d-printed", "additive manufacturing"],
     "additive_manufacturing", True),
    (["weld", "welding", "welded"],
     "requires_welding", True),
    (["cast", "casting", "molded", "molding"],
     "requires_casting_or_molding", True),
    (["machine", "machining", "cnc"],
     "requires_machining", True),
]

# Known product -> typical requirement presets (used when description matches
# a well-known product type, layered on top of keyword extraction).
PRODUCT_PRESETS = {
    r"bicycle|bike frame": {
        "weight_sensitive": True, "high_strength": True, "outdoor_use": True,
        "fatigue_resistant": True,
    },
    r"drone|uav": {"weight_sensitive": True, "high_strength": True},
    r"kitchen|cookware|pan|pot|utensil": {"food_safe": True, "corrosion_resistant": True, "high_temperature": True},
    r"medical implant|prosthetic|surgical": {"biocompatible": True, "corrosion_resistant": True},
    r"phone case|laptop case|electronics housing|enclosure": {"impact_tough": True, "aesthetic_priority": True},
    r"boat|marine|ship hull": {"marine_environment": True, "corrosion_resistant": True},
    r"engine|exhaust|turbine": {"high_temperature": True, "high_strength": True},
    r"gear|bearing|bushing": {"high_strength": True, "requires_machining": True},
    r"window|lens|eyewear|goggle": {"transparent": True, "impact_tough": True},
    r"furniture|table|chair": {"aesthetic_priority": True, "cost_sensitive": True},
    r"wiring|cable|electrical conductor|busbar": {"electrically_conductive": True},
    r"heat sink|cooling": {"thermally_conductive": True, "weight_sensitive": True},
    r"jewelry|ring|watch": {"aesthetic_priority": True, "corrosion_resistant": True},
    r"sporting good|baseball bat|hockey stick|ski|racket": {"impact_tough": True, "weight_sensitive": True},
}


def extract_requirements(description: str, constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Rule-based requirement extraction from free text + explicit constraints."""
    text = description.lower()
    requirements: Dict[str, Any] = {}

    for keywords, key, value in KEYWORD_RULES:
        if any(kw in text for kw in keywords):
            requirements[key] = value

    for pattern, preset in PRODUCT_PRESETS.items():
        if re.search(pattern, text):
            for k, v in preset.items():
                requirements.setdefault(k, v)

    # Merge explicit user constraints (these take priority)
    if constraints:
        requirements.update(constraints)

    if not requirements:
        requirements["general_purpose"] = True

    return requirements


# Maps a requirement flag to (material_attribute, condition_fn, weight)
def _score_material(material: Material, requirements: Dict[str, Any]) -> (float, List[str]):
    """Returns (fit_score 0-100, list of rationale strings)."""
    score = 50.0  # baseline
    reasons: List[str] = []

    def has(attr):
        return getattr(material, attr, None) is not None

    if requirements.get("weight_sensitive"):
        if has("density_g_cm3"):
            if material.density_g_cm3 <= 2.0:
                score += 15
                reasons.append("very low density supports weight-sensitive design")
            elif material.density_g_cm3 <= 4.5:
                score += 8
                reasons.append("moderate density acceptable for weight-sensitive use")
            else:
                score -= 10
                reasons.append("relatively dense, a drawback for weight-sensitive applications")

    if requirements.get("high_strength"):
        if has("tensile_strength_mpa"):
            if material.tensile_strength_mpa >= 500:
                score += 15
                reasons.append("high tensile strength suits load-bearing/structural use")
            elif material.tensile_strength_mpa >= 200:
                score += 6
                reasons.append("adequate tensile strength for moderate structural loads")
            else:
                score -= 8
                reasons.append("limited tensile strength, may not suit heavy structural loads")

    if requirements.get("marine_environment") or requirements.get("corrosion_resistant"):
        if has("corrosion_resistance_score"):
            if material.corrosion_resistance_score >= 8:
                score += 15
                reasons.append("excellent corrosion resistance for harsh/marine/chemical environments")
            elif material.corrosion_resistance_score >= 6:
                score += 6
                reasons.append("good corrosion resistance")
            else:
                score -= 10
                reasons.append("poor corrosion resistance without protective coating")

    if requirements.get("outdoor_use"):
        if has("corrosion_resistance_score") and material.corrosion_resistance_score >= 7:
            score += 8
            reasons.append("withstands outdoor weathering well")

    if requirements.get("high_temperature"):
        if has("melting_point_c"):
            if material.melting_point_c >= 1000:
                score += 15
                reasons.append("high melting point supports high-temperature service")
            elif material.melting_point_c >= 300:
                score += 5
            else:
                score -= 15
                reasons.append("low melting/softening point unsuitable for high-temperature use")

    if requirements.get("low_temperature"):
        if material.category == "Polymer" and material.subcategory == "Elastomer":
            score -= 5
            reasons.append("elastomers can stiffen/crack at cryogenic temperatures")
        if material.category == "Metal":
            score += 5
            reasons.append("metals generally retain toughness at low temperatures")

    if requirements.get("cost_sensitive"):
        if has("cost_usd_per_kg"):
            if material.cost_usd_per_kg <= 3:
                score += 15
                reasons.append("low material cost supports budget/high-volume production")
            elif material.cost_usd_per_kg <= 10:
                score += 5
            else:
                score -= 12
                reasons.append("relatively expensive, a drawback for cost-sensitive projects")

    if requirements.get("premium_grade"):
        if has("cost_usd_per_kg") and material.cost_usd_per_kg >= 15:
            score += 5
            reasons.append("premium-tier material consistent with no-expense-spared requirement")

    if requirements.get("sustainability_priority"):
        if has("sustainability_score"):
            if material.sustainability_score >= 8:
                score += 15
                reasons.append("excellent sustainability profile")
            elif material.sustainability_score >= 6:
                score += 6
            else:
                score -= 10
                reasons.append("lower sustainability score, consider recycled-content variants")

    if requirements.get("electrically_conductive"):
        if has("electrical_conductivity_ms_m"):
            if material.electrical_conductivity_ms_m >= 10:
                score += 18
                reasons.append("excellent electrical conductivity")
            elif material.electrical_conductivity_ms_m >= 1:
                score += 8
            else:
                score -= 15
                reasons.append("poor electrical conductivity")

    if requirements.get("electrically_insulating"):
        if has("electrical_conductivity_ms_m"):
            if material.electrical_conductivity_ms_m < 0.001:
                score += 15
                reasons.append("excellent electrical insulator")
            else:
                score -= 10
                reasons.append("electrically conductive, unsuitable as an insulator")

    if requirements.get("thermally_conductive"):
        if has("thermal_conductivity_w_mk"):
            if material.thermal_conductivity_w_mk >= 100:
                score += 15
                reasons.append("excellent thermal conductivity for heat dissipation")
            elif material.thermal_conductivity_w_mk >= 20:
                score += 5
            else:
                score -= 10
                reasons.append("poor thermal conductivity, not ideal for heat dissipation")

    if requirements.get("flexible"):
        if has("elastic_modulus_gpa"):
            if material.elastic_modulus_gpa <= 1:
                score += 15
                reasons.append("low elastic modulus gives high flexibility")
            elif material.elastic_modulus_gpa <= 5:
                score += 6
            else:
                score -= 10
                reasons.append("high stiffness, not very flexible")

    if requirements.get("impact_tough"):
        if material.category in ("Ceramic",):
            score -= 12
            reasons.append("ceramics are brittle and fracture rather than deform under impact")
        if material.category in ("Metal", "Polymer") and material.subcategory not in ("Oxide Ceramic",):
            score += 6
            reasons.append("good impact toughness relative to brittle alternatives")

    if requirements.get("biocompatible"):
        bio_friendly = ["Titanium", "Stainless Steel 316", "PEEK", "Zirconia", "Silicone"]
        if any(b.lower() in material.name.lower() for b in bio_friendly):
            score += 20
            reasons.append("established biocompatible material used in medical applications")
        else:
            score -= 5

    if requirements.get("food_safe"):
        food_friendly = ["Stainless Steel 304", "Stainless Steel 316", "HDPE", "Silicone"]
        if any(f.lower() in material.name.lower() for f in food_friendly):
            score += 18
            reasons.append("commonly approved for food-contact applications")
        else:
            score -= 5

    if requirements.get("transparent"):
        if material.name in ("Polycarbonate (PC)",):
            score += 25
            reasons.append("optically transparent and impact resistant")
        elif material.category != "Polymer":
            score -= 20
            reasons.append("not available in transparent form")

    if requirements.get("aesthetic_priority"):
        aesthetic = ["Brass", "Copper", "Titanium", "Ash Wood", "Bamboo"]
        if any(a.lower() in material.name.lower() for a in aesthetic):
            score += 8
            reasons.append("attractive natural finish")

    if requirements.get("fatigue_resistant"):
        if material.category in ("Metal", "Composite"):
            score += 6
            reasons.append("good fatigue resistance for cyclic structural loading")
        if material.category == "Ceramic":
            score -= 8
            reasons.append("ceramics have poor fatigue/impact tolerance")

    if requirements.get("requires_welding"):
        if has("weldability_score"):
            if material.weldability_score >= 7:
                score += 10
                reasons.append("good weldability simplifies fabrication")
            else:
                score -= 8
                reasons.append("difficult to weld, may need alternative joining methods")

    if requirements.get("requires_machining"):
        if has("machinability_score"):
            if material.machinability_score >= 7:
                score += 8
                reasons.append("good machinability reduces manufacturing cost/time")
            else:
                score -= 6
                reasons.append("difficult to machine, increases tooling cost and cycle time")

    if requirements.get("requires_casting_or_molding"):
        if material.category in ("Metal", "Polymer"):
            score += 5
            reasons.append("well suited to casting/molding processes")

    if requirements.get("additive_manufacturing"):
        am_friendly = ["Titanium", "Inconel", "Nylon", "ABS", "PEEK"]
        if any(a.lower() in material.name.lower() for a in am_friendly):
            score += 10
            reasons.append("established 3D printing/additive manufacturing material")

    # Clamp 0-100
    score = max(0.0, min(100.0, score))
    return score, reasons


def recommend_materials(
    db: Session,
    description: str,
    constraints: Optional[Dict[str, Any]] = None,
    top_n: int = 5,
) -> Dict[str, Any]:
    """Main entry point: extract requirements, score all materials, return ranked results."""
    requirements = extract_requirements(description, constraints)
    materials = get_all_materials(db)

    scored = []
    for m in materials:
        fit_score, reasons = _score_material(m, requirements)
        scored.append({"material": m, "fit_score": fit_score, "reasons": reasons})

    scored.sort(key=lambda x: x["fit_score"], reverse=True)

    top_results = scored[:top_n]
    alternatives = [s["material"].name for s in scored[top_n:top_n + 5]]

    recommended = []
    for s in top_results:
        m = s["material"]
        rationale = "; ".join(s["reasons"]) if s["reasons"] else "Balanced general-purpose properties for this application."
        recommended.append({
            "name": m.name,
            "fit_score": round(s["fit_score"], 1),
            "rationale": rationale.capitalize(),
            "estimated_cost_usd_per_kg": m.cost_usd_per_kg,
        })

    tradeoff_summary = _build_tradeoff_summary(top_results, requirements)
    cost_breakdown = _build_cost_breakdown(top_results)
    manufacturing_recs = _build_manufacturing_recommendations(top_results)

    return {
        "extracted_requirements": requirements,
        "recommended_materials": recommended,
        "alternatives_considered": alternatives,
        "tradeoff_summary": tradeoff_summary,
        "estimated_cost_breakdown": cost_breakdown,
        "manufacturing_recommendations": manufacturing_recs,
    }


def _build_tradeoff_summary(top_results: List[Dict], requirements: Dict[str, Any]) -> str:
    if not top_results:
        return "No suitable materials found in the database for this query."

    top = top_results[0]["material"]
    lines = [
        f"The top recommendation is {top.name} (fit score "
        f"{top_results[0]['fit_score']:.0f}/100) based on the extracted requirements: "
        f"{', '.join(k.replace('_', ' ') for k in requirements.keys())}."
    ]

    if len(top_results) > 1:
        second = top_results[1]["material"]
        lines.append(
            f"{second.name} is a strong alternative if "
            + (
                "cost is a larger concern" if (second.cost_usd_per_kg or 0) < (top.cost_usd_per_kg or 0)
                else "additional strength or durability is needed"
            )
            + "."
        )

    if top.tradeoffs:
        try:
            tradeoffs = top.tradeoffs if isinstance(top.tradeoffs, dict) else None
        except Exception:
            tradeoffs = None

    return " ".join(lines)


def _build_cost_breakdown(top_results: List[Dict]) -> Dict[str, Any]:
    breakdown = {}
    for s in top_results:
        m = s["material"]
        if m.cost_usd_per_kg is not None:
            breakdown[m.name] = {
                "cost_usd_per_kg": m.cost_usd_per_kg,
                "cost_tier": m.cost_tier,
                "estimated_cost_per_1kg_part": round(m.cost_usd_per_kg * 1.0, 2),
                "estimated_cost_per_10kg_part": round(m.cost_usd_per_kg * 10.0, 2),
            }
    return breakdown


def _build_manufacturing_recommendations(top_results: List[Dict]) -> List[str]:
    recs = []
    for s in top_results[:3]:
        m = s["material"]
        processes = m.common_processes
        if processes:
            try:
                import json as _json
                process_list = _json.loads(processes) if isinstance(processes, str) else processes
                recs.append(f"For {m.name}: recommended processes are {', '.join(process_list)}.")
            except Exception:
                pass
    return recs
