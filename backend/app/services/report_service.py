"""
MaterialMind AI - Report Generation Service
Builds a structured engineering report (sections of data + narrative) for
one or more materials, suitable for rendering in the frontend or exporting.
"""
from datetime import datetime, timezone
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from app.services.material_service import (
    get_material_by_name,
    material_to_dict,
    build_comparison,
)


def generate_report(db: Session, title: str, material_names: List[str]) -> Dict[str, Any]:
    materials = []
    missing = []
    for name in material_names:
        m = get_material_by_name(db, name)
        if m:
            materials.append(m)
        else:
            missing.append(name)

    sections = []

    sections.append({
        "heading": "Executive Summary",
        "type": "text",
        "content": (
            f"This report covers {len(materials)} material(s): "
            f"{', '.join(m.name for m in materials)}. "
            + (f"Note: the following requested materials were not found in the database and "
               f"were excluded: {', '.join(missing)}. " if missing else "")
            + "Property data and cost figures are derived from MaterialMind's curated material database."
        )
    })

    for m in materials:
        d = material_to_dict(m)
        sections.append({
            "heading": f"Material Profile: {m.name}",
            "type": "material_profile",
            "content": d,
        })

    if len(materials) >= 2:
        comparison = build_comparison(materials)
        sections.append({
            "heading": "Comparative Analysis",
            "type": "comparison_table",
            "content": {
                "metrics": [metric.model_dump() for metric in comparison.metrics],
                "narrative": comparison.narrative,
            },
        })

    sections.append({
        "heading": "Manufacturing Considerations",
        "type": "text",
        "content": _manufacturing_section(materials),
    })

    sections.append({
        "heading": "Cost Summary",
        "type": "cost_table",
        "content": {
            m.name: {
                "cost_usd_per_kg": m.cost_usd_per_kg,
                "cost_tier": m.cost_tier,
            } for m in materials
        }
    })

    return {
        "title": title,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sections": sections,
        "materials": [m.name for m in materials],
    }


def _manufacturing_section(materials) -> str:
    if not materials:
        return "No materials available to generate manufacturing guidance."
    lines = []
    for m in materials:
        import json
        try:
            processes = json.loads(m.common_processes) if m.common_processes else []
        except (json.JSONDecodeError, TypeError):
            processes = []
        if processes:
            lines.append(f"{m.name} is typically processed via {', '.join(processes)}.")
        if m.machinability_score is not None and m.machinability_score < 4:
            lines.append(f"Note: {m.name} has low machinability ({m.machinability_score}/10) — expect higher tooling wear and cycle times.")
        if m.weldability_score is not None and m.weldability_score < 4:
            lines.append(f"Note: {m.name} has poor weldability ({m.weldability_score}/10) — consider mechanical fastening or adhesive bonding instead.")
    return " ".join(lines) if lines else "Standard manufacturing practices apply for the selected materials."
