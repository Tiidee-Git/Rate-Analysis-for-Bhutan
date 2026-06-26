"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date

# ==================== Location Schemas ====================
class LocationBase(BaseModel):
    name: str
    code: str
    region: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class LocationCreate(LocationBase):
    pass

class LocationResponse(LocationBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ==================== BSR Item Schemas ====================
class BSRItemBase(BaseModel):
    item_code: str
    description: str
    unit: str
    chapter: Optional[str] = None
    sub_section: Optional[str] = None
    specification: Optional[str] = None

class BSRItemCreate(BSRItemBase):
    location_id: Optional[int] = None

class BSRItemResponse(BSRItemBase):
    id: int
    location_id: Optional[int] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ==================== LMC Labour Schemas ====================
class LMCLabourBase(BaseModel):
    labour_type: str
    quantity: float
    unit: str = "per unit"
    coefficient: float
    base_wage_rate: Optional[float] = None
    notes: Optional[str] = None

class LMCLabourCreate(LMCLabourBase):
    item_id: int

class LMCLabourResponse(LMCLabourBase):
    id: int
    item_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ==================== LMC Material Schemas ====================
class LMCMaterialBase(BaseModel):
    material_type: str
    quantity: float
    unit: str
    coefficient: float
    base_cost_per_unit: Optional[float] = None
    wastage_percentage: float = 0.0
    notes: Optional[str] = None

class LMCMaterialCreate(LMCMaterialBase):
    item_id: int

class LMCMaterialResponse(LMCMaterialBase):
    id: int
    item_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ==================== LMC Machinery Schemas ====================
class LMCMachineryBase(BaseModel):
    equipment_type: str
    quantity: float
    unit: str = "per unit"
    coefficient: float
    daily_rate_base: Optional[float] = None
    notes: Optional[str] = None

class LMCMachineryCreate(LMCMachineryBase):
    item_id: int

class LMCMachineryResponse(LMCMachineryBase):
    id: int
    item_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ==================== Market Rate Schemas ====================
class MarketRateBase(BaseModel):
    rate_type: str  # 'labour', 'material', 'machinery'
    category: str
    current_rate: float
    unit: Optional[str] = None
    source: str = "MANUAL_INPUT"
    ai_confidence_score: Optional[float] = None
    notes: Optional[str] = None

class MarketRateCreate(MarketRateBase):
    location_id: int
    rate_date: date

class MarketRateResponse(MarketRateBase):
    id: int
    location_id: int
    rate_date: date
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# ==================== Item Lookup Schemas ====================
class ItemLookupRequest(BaseModel):
    item_code: str = Field(..., description="Official BSR item code")
    location_id: int = Field(..., description="Location ID for rate analysis")

class ItemLookupResponse(BaseModel):
    item: BSRItemResponse
    labour_components: List[LMCLabourResponse]
    material_components: List[LMCMaterialResponse]
    machinery_components: List[LMCMachineryResponse]

# ==================== Market Rate Generation Schemas ====================
class MarketRateGenerationRequest(BaseModel):
    item_code: str
    location_id: int
    use_ai: bool = True
    ai_model: str = "gpt-4o"
    manual_overrides: Optional[Dict[str, float]] = None
    # manual_overrides format: {"labour_type": rate, "material_type": rate, "equipment_type": rate}

class MarketRateGenerationResponse(BaseModel):
    location_id: int
    rate_date: date
    labour_rates: Dict[str, float]
    material_rates: Dict[str, float]
    machinery_rates: Dict[str, float]
    ai_confidence_score: Optional[float] = None
    generated_at: datetime

# ==================== Rate Calculation Schemas ====================
class ComponentBreakdown(BaseModel):
    component_name: str
    component_type: str  # 'labour', 'material', 'machinery'
    coefficient: float
    unit_rate: float
    total_cost: float
    notes: Optional[str] = None

class StatutoryCharges(BaseModel):
    hand_tools_equipment: float
    lubrication_maintenance: float
    material_wastage: float
    water_charges: float
    total_statutory: float

class RateAnalysisRequest(BaseModel):
    item_code: str
    location_id: int
    labour_rates: Dict[str, float]  # {labour_type: rate}
    material_rates: Dict[str, float]  # {material_type: rate}
    machinery_rates: Dict[str, float]  # {equipment_type: rate}
    cpoh_percentage: float = 10.0

class RateAnalysisResponse(BaseModel):
    item_code: str
    item_description: str
    location_name: str
    unit: str
    
    # Component breakdown
    components: List[ComponentBreakdown]
    labour_cost_total: float
    material_cost_total: float
    machinery_cost_total: float
    base_cost_subtotal: float
    
    # Statutory charges (BSR 2026)
    statutory_charges: StatutoryCharges
    
    # CPOH
    cpoh_percentage: float
    cpoh_amount: float
    
    # Final rate
    final_rate_per_unit: float
    rate_unit: str
    
    # Additional info
    analysis_date: date
    bsr_reference_rate: Optional[float] = None
    variance_from_bsr: Optional[float] = None

class RateAnalysisHistoryResponse(BaseModel):
    id: int
    item_code: str
    location_name: str
    final_rate_per_unit: float
    rate_date: date
    analysis_details: Optional[Dict[str, Any]] = None
    created_at: datetime

# ==================== AI Pricing Request/Response ====================
class AIMarketPricingRequest(BaseModel):
    item_code: str
    location_code: str
    labour_types: List[str]
    material_types: List[str]
    equipment_types: List[str]

class AIMarketPricingResponse(BaseModel):
    success: bool
    location: str
    generated_rates: Dict[str, float]
    sources_consulted: List[str]
    confidence_score: float
    generated_at: datetime
    notes: Optional[str] = None

# ==================== Batch Analysis Schemas ====================
class BatchItemAnalysisRequest(BaseModel):
    item_codes: List[str]
    location_id: int
    use_ai_pricing: bool = True

class BatchItemAnalysisResponse(BaseModel):
    total_items: int
    successful: int
    failed: int
    analyses: List[RateAnalysisResponse]
    timestamp: datetime

# ==================== Error Response ====================
class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    code: int
