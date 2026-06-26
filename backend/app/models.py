"""
SQLAlchemy ORM Models - Database schema definitions
"""

from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, ForeignKey, Date, JSON, Numeric, CheckConstraint, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Location(Base):
    __tablename__ = "locations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    code = Column(String(20), unique=True, nullable=False)
    region = Column(String(100))
    latitude = Column(Numeric(10, 8))
    longitude = Column(Numeric(11, 8))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    bsr_items = relationship("BSRItem", back_populates="location", cascade="all, delete-orphan")
    rate_analyses = relationship("RateAnalysis", back_populates="location", cascade="all, delete-orphan")
    market_rates = relationship("MarketRate", back_populates="location", cascade="all, delete-orphan")

class BSRItem(Base):
    __tablename__ = "bsr_items"
    
    id = Column(Integer, primary_key=True, index=True)
    item_code = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    unit = Column(String(20), nullable=False)
    chapter = Column(String(100), index=True)
    sub_section = Column(String(100))
    location_id = Column(Integer, ForeignKey("locations.id"))
    specification = Column(Text)
    remarks = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    location = relationship("Location", back_populates="bsr_items")
    lmc_labour = relationship("LMCLabour", back_populates="item", cascade="all, delete-orphan")
    lmc_materials = relationship("LMCMaterial", back_populates="item", cascade="all, delete-orphan")
    lmc_machinery = relationship("LMCMachinery", back_populates="item", cascade="all, delete-orphan")
    rate_analyses = relationship("RateAnalysis", back_populates="item", cascade="all, delete-orphan")

class LMCLabour(Base):
    __tablename__ = "lmc_labour"
    
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("bsr_items.id", ondelete="CASCADE"), nullable=False, index=True)
    labour_type = Column(String(100), nullable=False)
    quantity = Column(Numeric(10, 4), nullable=False)
    unit = Column(String(20), default="per unit")
    coefficient = Column(Numeric(12, 6), nullable=False)
    base_wage_rate = Column(Numeric(12, 2))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    item = relationship("BSRItem", back_populates="lmc_labour")

class LMCMaterial(Base):
    __tablename__ = "lmc_materials"
    
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("bsr_items.id", ondelete="CASCADE"), nullable=False, index=True)
    material_type = Column(String(100), nullable=False)
    quantity = Column(Numeric(10, 4), nullable=False)
    unit = Column(String(20), nullable=False)
    coefficient = Column(Numeric(12, 6), nullable=False)
    base_cost_per_unit = Column(Numeric(12, 2))
    wastage_percentage = Column(Numeric(5, 2), default=0)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    item = relationship("BSRItem", back_populates="lmc_materials")

class LMCMachinery(Base):
    __tablename__ = "lmc_machinery"
    
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("bsr_items.id", ondelete="CASCADE"), nullable=False, index=True)
    equipment_type = Column(String(100), nullable=False)
    quantity = Column(Numeric(10, 4), nullable=False)
    unit = Column(String(20), default="per unit")
    coefficient = Column(Numeric(12, 6), nullable=False)
    daily_rate_base = Column(Numeric(12, 2))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    item = relationship("BSRItem", back_populates="lmc_machinery")

class MarketRate(Base):
    __tablename__ = "market_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False, index=True)
    rate_type = Column(String(50), nullable=False)  # 'labour', 'material', 'machinery'
    category = Column(String(100), nullable=False)
    current_rate = Column(Numeric(12, 2), nullable=False)
    unit = Column(String(20))
    rate_date = Column(Date, nullable=False, index=True)
    source = Column(String(50))  # 'AI_GENERATED', 'MANUAL_INPUT', 'MARKET_API'
    ai_confidence_score = Column(Numeric(5, 2))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    location = relationship("Location", back_populates="market_rates")
    
    # Unique constraint
    __table_args__ = (
        UniqueConstraint('location_id', 'rate_type', 'category', 'rate_date', name='uq_market_rate_key'),
    )

class RateAnalysis(Base):
    __tablename__ = "rate_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("bsr_items.id"), nullable=False, index=True)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    
    # Component costs
    labour_cost_total = Column(Numeric(14, 2), nullable=False)
    material_cost_total = Column(Numeric(14, 2), nullable=False)
    machinery_cost_total = Column(Numeric(14, 2), nullable=False)
    base_cost_subtotal = Column(Numeric(14, 2), nullable=False)
    
    # Statutory charges
    hand_tools_equipment_charge = Column(Numeric(14, 2))
    lubrication_maintenance_charge = Column(Numeric(14, 2))
    material_wastage_charge = Column(Numeric(14, 2))
    water_charges = Column(Numeric(14, 2))
    statutory_charges_total = Column(Numeric(14, 2), nullable=False)
    
    # Profit & Overhead
    cpoh_percentage = Column(Numeric(5, 2), default=10)
    cpoh_amount = Column(Numeric(14, 2), nullable=False)
    
    # Final rate
    final_rate_per_unit = Column(Numeric(14, 2), nullable=False)
    
    # Metadata
    rate_date = Column(Date, nullable=False, index=True)
    analysis_details = Column(JSON)  # Stores detailed component breakdown
    bsr_reference_rate = Column(Numeric(14, 2))
    variance_percentage = Column(Numeric(8, 2))
    user_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    item = relationship("BSRItem", back_populates="rate_analyses")
    location = relationship("Location", back_populates="rate_analyses")
