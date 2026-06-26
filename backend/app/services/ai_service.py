"""
MaterialMind AI - AI Chat Service
Integrates with a locally-running Ollama instance (free, no API key) to power
the AI Chat feature. Material data retrieved from the DB/vector store is
injected as grounding context (lightweight RAG) so the LLM's answers stay
factually anchored to MaterialMind's own material records.

If Ollama is unreachable (e.g. not installed, or deployed on a host without
GPU/local model serving), the service transparently falls back to a
rule-based responder so the application never hard-fails.
"""
import json
import re
from typing import List, Dict, Any, Optional

import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.material_service import get_all_materials, search_materials
from app.services.recommendation_engine import extract_requirements, recommend_materials


SYSTEM_PROMPT = """You are MaterialMind AI, an expert materials engineering assistant.
You help users select materials for products, compare material properties, explain
engineering tradeoffs, and give manufacturing guidance. Always be precise, cite
concrete numeric properties when available in the provided CONTEXT, and keep
answers focused and practical. If the CONTEXT does not contain a material the
user asks about, say so honestly rather than inventing property values.
Keep responses concise (under 250 words) unless the user asks for a detailed report."""


def _detect_intent(message: str) -> str:
    text = message.lower()
    if any(w in text for w in ["compare", "vs", "versus", "difference between"]):
        return "comparison"
    if any(w in text for w in ["manufacture", "make a", "build a", "produce a", "design a", "want to create"]):
        return "product_analysis"
    # Repair/maintenance phrasing - "waterproof this crack", "seal a leak",
    # "fix this before it rains" - routes to the recommendation engine rather
    # than falling through to the generic fallback message.
    if any(w in text for w in [
        "waterproof", "water proof", "leak", "crack", "seal", "patch",
        "repair", "fix this", "fix a", "fix my",
    ]):
        return "product_analysis"
    # Catches common recommendation phrasings that don't use "manufacture/build/make",
    # e.g. "What material should I use for a drone?", "best metal for a phone case",
    # "what's a good lightweight metal for a drone". Regexes allow adjectives
    # between the question word and the material noun (material/metal/alloy/plastic).
    recommendation_regexes = [
        r"\b(what|which)('s|\s+is|\s+are)?\b.{0,25}\b(material|metal|alloy|plastic|polymer|composite)s?\b",
        r"\bmaterials?\s+should\s+i\s+use\b",
        r"\b(best|good|ideal|suitable|recommended)\b.{0,25}\b(material|metal|alloy|plastic|polymer|composite)s?\s+for\b",
        r"\brecommend\b.{0,15}\b(material|metal|alloy)\b",
        r"\bsuggest\b.{0,15}\b(material|metal|alloy)\b",
    ]
    if any(re.search(p, text) for p in recommendation_regexes):
        return "product_analysis"
    if any(w in text for w in ["cost", "price", "expensive", "cheap"]):
        return "cost_inquiry"
    if any(w in text for w in ["sustainable", "eco", "recycl", "environment"]):
        return "sustainability_inquiry"
    if any(w in text for w in ["composition", "made of", "chemical structure", "formula"]):
        return "composition_inquiry"
    return "general"


def _extract_mentioned_materials(db: Session, message: str) -> List[Any]:
    """Find materials whose name (or its full simplified form) appears in the
    message. Requires the complete simplified name as a substring rather than
    matching on a couple of shared leading tokens, which previously caused
    false positives between similarly-named grades (e.g. 'Titanium Grade 2'
    matching when only 'Titanium Grade 5' was mentioned)."""
    all_materials = get_all_materials(db)
    found = []
    text = message.lower()
    for m in all_materials:
        name_lower = m.name.lower()
        # Strip parenthetical suffixes, e.g. "Titanium Grade 5 (Ti-6Al-4V)" -> "titanium grade 5"
        simplified = re.sub(r"\(.*?\)", "", name_lower).strip()
        # Also check the content inside parentheses on its own, e.g. "Ti-6Al-4V" or "CFRP"
        paren_match = re.search(r"\((.*?)\)", name_lower)
        paren_content = paren_match.group(1).strip() if paren_match else None

        if name_lower in text or (simplified and simplified in text):
            found.append(m)
            continue
        if paren_content and len(paren_content) > 2 and paren_content in text:
            found.append(m)
            continue
        # Fall back to matching on every significant token of the simplified
        # name (not just the first two), so distinguishing tokens like grade
        # numbers or alloy designations are required for a match. Numeric
        # tokens are always kept regardless of length (e.g. the "2" in
        # "Titanium Grade 2" is exactly what distinguishes it from "Grade 5"),
        # while short non-numeric tokens (a, of, cp) are dropped as noise.
        tokens = [t for t in re.split(r"[\s\-/]+", simplified) if len(t) >= 3 or t.isdigit()]
        if tokens and all(t in text for t in tokens):
            found.append(m)
    return found


def _build_context(db: Session, message: str, mentioned_materials: List[Any]) -> str:
    """Builds a grounding context block from relevant material records."""
    materials_to_include = mentioned_materials[:6]

    if not materials_to_include:
        # fall back to keyword search across the DB
        results = search_materials(db, message)
        materials_to_include = results[:5]

    if not materials_to_include:
        return "No directly matching materials found in the MaterialMind database."

    context_blocks = []
    for m in materials_to_include:
        context_blocks.append(
            f"Material: {m.name}\n"
            f"  Category: {m.category} / {m.subcategory}\n"
            f"  Formula: {m.formula}\n"
            f"  Density: {m.density_g_cm3} g/cm3\n"
            f"  Tensile Strength: {m.tensile_strength_mpa} MPa | Yield Strength: {m.yield_strength_mpa} MPa\n"
            f"  Elastic Modulus: {m.elastic_modulus_gpa} GPa\n"
            f"  Hardness: {m.hardness_value} {m.hardness_scale}\n"
            f"  Melting Point: {m.melting_point_c} C\n"
            f"  Thermal Conductivity: {m.thermal_conductivity_w_mk} W/mK\n"
            f"  Corrosion Resistance: {m.corrosion_resistance_score}/10 | Sustainability: {m.sustainability_score}/10\n"
            f"  Cost: ${m.cost_usd_per_kg}/kg ({m.cost_tier})\n"
            f"  Description: {m.description}"
        )
    return "\n\n".join(context_blocks)


async def _call_ollama(prompt: str, system: str = SYSTEM_PROMPT) -> Optional[str]:
    """Calls local Ollama /api/chat endpoint. Returns None on any failure.

    Uses a short connect timeout (2s) separate from the read timeout
    (OLLAMA_TIMEOUT_SECONDS, default 60s) — Ollama not being installed/running
    should fail almost instantly rather than making every chat message wait
    out a long timeout before falling back to the rule-based responder.
    The longer read timeout only matters once a connection succeeds, to
    accommodate slower model inference.

    Failures are logged (not silently swallowed) so connectivity issues with
    an installed-and-running Ollama are visible in the backend console
    instead of just always falling back with no explanation."""
    url = f"{settings.OLLAMA_BASE_URL}/api/chat"
    try:
        timeout = httpx.Timeout(connect=5.0, read=settings.OLLAMA_TIMEOUT_SECONDS, write=5.0, pool=5.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                url,
                json={
                    "model": settings.OLLAMA_MODEL,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                    "stream": False,
                },
            )
            if response.status_code != 200:
                print(f"[ollama] HTTP {response.status_code} from {url}: {response.text[:300]}")
                return None
            data = response.json()
            content = data.get("message", {}).get("content")
            if not content:
                print(f"[ollama] Unexpected response shape, no message.content: {data}")
            return content
    except httpx.ConnectError as e:
        print(f"[ollama] Connection failed to {url}: {e}. Is 'ollama serve' running and reachable?")
        return None
    except httpx.TimeoutException as e:
        print(f"[ollama] Request timed out to {url}: {e}. Model may be slow to load on first call.")
        return None
    except httpx.HTTPError as e:
        print(f"[ollama] HTTP error calling {url}: {e}")
        return None
    except Exception as e:
        print(f"[ollama] Unexpected error calling {url}: {type(e).__name__}: {e}")
        return None


def _check_out_of_scope(message: str) -> Optional[str]:
    """The material database covers structural/engineering materials (metals,
    polymers, ceramics, composites) - not consumer repair products like
    sealants, caulks, or waterproofing membranes. Returns an honest scope
    note instead of letting the recommendation engine confidently suggest
    an unrelated structural material (e.g. titanium) for a home-repair task,
    or None if the query is in-scope."""
    text = message.lower()
    waterproofing_signals = ["waterproof", "water proof", "leak", "crack", "seal", "patch", "caulk", "grout"]
    if any(s in text for s in waterproofing_signals):
        return (
            "MaterialMind AI's database is focused on structural and engineering materials "
            "(metals, polymers, ceramics, composites) used in product design and manufacturing, "
            "rather than consumer repair products like sealants, caulks, or waterproofing membranes. "
            "For sealing small cracks before rain, a polyurethane or silicone-based exterior sealant "
            "or hydraulic cement (for masonry) is typically used, available at any hardware store. "
            "I can help if you're asking about the engineering material a surface or structure is "
            "made from (e.g. concrete, steel, aluminum) rather than the sealant itself."
        )
    return None


def _rule_based_fallback(db: Session, message: str, intent: str, mentioned_materials: List[Any]) -> str:
    """Deterministic fallback responder used when Ollama is unavailable."""
    if intent == "comparison" and len(mentioned_materials) >= 2:
        from app.services.material_service import build_comparison
        comparison = build_comparison(mentioned_materials[:4])
        return comparison.narrative

    if intent == "product_analysis":
        out_of_scope_note = _check_out_of_scope(message)
        if out_of_scope_note:
            return out_of_scope_note

        result = recommend_materials(db, message)
        top = result["recommended_materials"][:3]
        if not top:
            return "I couldn't find suitable materials for that product in the current database."
        lines = [f"Based on your description, here are my top recommendations:"]
        for r in top:
            lines.append(f"- {r['name']} (fit score {r['fit_score']}/100): {r['rationale']}")
        return " ".join(lines)

    if mentioned_materials:
        m = mentioned_materials[0]
        return (
            f"{m.name} is a {m.subcategory or m.category.lower()} with density {m.density_g_cm3} g/cm3, "
            f"tensile strength {m.tensile_strength_mpa} MPa, and costs approximately ${m.cost_usd_per_kg}/kg "
            f"({m.cost_tier} cost tier). {m.description or ''} "
            f"Corrosion resistance: {m.corrosion_resistance_score}/10. Sustainability: {m.sustainability_score}/10."
        )

    return (
        "I can help you select materials, compare engineering properties, estimate costs, "
        "and recommend manufacturing processes. Try asking things like 'Compare Aluminum 6061 "
        "and Titanium Grade 5' or 'I want to manufacture a bicycle frame'. "
        "(Note: the local AI model is currently unavailable, so this is a database-driven response.)"
    )


async def generate_chat_response(
    db: Session,
    message: str,
    history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    intent = _detect_intent(message)
    mentioned_materials = _extract_mentioned_materials(db, message)
    context = _build_context(db, message, mentioned_materials)

    history_text = ""
    if history:
        recent = history[-6:]
        history_text = "\n".join(f"{h['role'].upper()}: {h['content']}" for h in recent)

    prompt = (
        f"CONTEXT (verified material data from MaterialMind database):\n{context}\n\n"
        + (f"CONVERSATION HISTORY:\n{history_text}\n\n" if history_text else "")
        + f"USER QUESTION: {message}\n\n"
        "Answer using the CONTEXT above where relevant. If asked to compare materials, "
        "structure your answer with clear property-by-property comparisons."
    )

    ai_reply = await _call_ollama(prompt)

    used_fallback = False
    if ai_reply is None:
        ai_reply = _rule_based_fallback(db, message, intent, mentioned_materials)
        used_fallback = True

    suggested_actions = []
    if intent == "comparison":
        suggested_actions.append("view_comparison_chart")
    if intent == "product_analysis":
        suggested_actions.append("run_full_product_analysis")
    if mentioned_materials:
        suggested_actions.append("view_material_details")

    return {
        "reply": ai_reply,
        "referenced_materials": [m.name for m in mentioned_materials],
        "suggested_actions": suggested_actions,
        "intent": intent,
        "used_fallback": used_fallback,
    }
