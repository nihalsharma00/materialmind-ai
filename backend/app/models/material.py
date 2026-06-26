"""
MaterialMind AI - Material Model
The core structured material record used throughout the application.
"""
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func

from app.db.session import Base


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True, unique=True)
    category = Column(String(80), nullable=False, index=True)  # e.g. Metal, Polymer, Ceramic, Composite
    subcategory = Column(String(80), nullable=True)  # e.g. "Aluminum Alloy", "Thermoplastic"

    formula = Column(String(120), nullable=True)
    composition = Column(Text, nullable=True)  # JSON string: {"Al": 97.9, "Mg": 1.0, "Si": 0.6, ...}

    # Thermal properties
    melting_point_c = Column(Float, nullable=True)
    boiling_point_c = Column(Float, nullable=True)
    thermal_conductivity_w_mk = Column(Float, nullable=True)  # W/(m·K)

    # Electrical properties
    electrical_conductivity_ms_m = Column(Float, nullable=True)  # MS/m

    # Mechanical properties
    density_g_cm3 = Column(Float, nullable=True)
    elastic_modulus_gpa = Column(Float, nullable=True)
    tensile_strength_mpa = Column(Float, nullable=True)
    yield_strength_mpa = Column(Float, nullable=True)
    hardness_value = Column(Float, nullable=True)
    hardness_scale = Column(String(20), nullable=True)  # Brinell, Vickers, Rockwell C, Shore D, Mohs

    # Qualitative / scored properties (1-10 scale unless noted)
    corrosion_resistance_score = Column(Float, nullable=True)  # 1 (poor) - 10 (excellent)
    sustainability_score = Column(Float, nullable=True)        # 1 (poor) - 10 (excellent)
    machinability_score = Column(Float, nullable=True)         # 1 (hard) - 10 (easy)
    weldability_score = Column(Float, nullable=True)           # 1 (hard) - 10 (easy)
    recyclability_score = Column(Float, nullable=True)         # 1 (poor) - 10 (excellent)

    # Cost
    cost_usd_per_kg = Column(Float, nullable=True)
    cost_tier = Column(String(20), nullable=True)  # Low, Medium, High, Premium

    # Manufacturing
    common_processes = Column(Text, nullable=True)  # JSON list: ["CNC Machining", "Die Casting"]
    typical_applications = Column(Text, nullable=True)  # JSON list

    # Descriptive
    description = Column(Text, nullable=True)
    tradeoffs = Column(Text, nullable=True)  # JSON: {"pros": [...], "cons": [...]}

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
