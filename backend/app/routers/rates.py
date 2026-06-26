"""
API Routes for Market Rate Operations
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Dict, Optional
from datetime import date

from app.database import get_db
from app.services.lmc_service import LMCService
from app.services.ai_pricing_service import AIMarketPricingService
from app.services.rate_calculator import RateCalculator
from app.schemas import (
    MarketRateGenerationRequest, MarketRateGenerationResponse,
    MarketRateResponse, MarketRateCreate
)
from app.models import MarketRate

router = APIRouter()

@router.post("/market-rates/generate", response_model=MarketRateGenerationResponse, tags=["Rates"])
async def generate_market_rates(
    request: MarketRateGenerationRequest,
    db: Session = Depends(get_db)
):
    """
    Generate current market rates using AI with web search
    
    This endpoint:
    1. Fetches LMC coefficients for the item
    2. Calls AI service to generate current market rates
    3. Applies any manual overrides provided
    4. Returns structured rate data
    
    Example request:
    {
        "item_code": "CC-001",
        "location_id": 1,
        "use_ai": true,
        "ai_model": "gpt-4o",
        "manual_overrides": {
            "Skilled Concrete Finisher": 500,
            "Unskilled Labour": 400
        }
    }
    """
    
    # Validate item exists
    item = LMCService.get_item_by_code(db, request.item_code)
    if not item:
        raise HTTPException(
            status_code=404,
            detail=f"Item code '{request.item_code}' not found"
        )
    
    # Validate location exists
    location = LMCService.get_location_by_id(db, request.location_id)
    if not location:
        raise HTTPException(
            status_code=404,
            detail=f"Location with ID {request.location_id} not found"
        )
    
    # Get component names for AI pricing
    components = LMCService.get_component_names(db, item.id)
    
    # Generate rates
    market_rates = AIMarketPricingService.generate_market_rates(
        location_name=location.name,
        labour_types=components['labour'],
        material_types=components['material'],
        equipment_types=components['machinery'],
        manual_overrides=request.manual_overrides
    )
    
    # Set location_id in response
    market_rates.location_id = request.location_id
    
    return market_rates

@router.post("/market-rates", response_model=MarketRateResponse, tags=["Rates"])
async def create_market_rate(
    market_rate: MarketRateCreate,
    db: Session = Depends(get_db)
):
    """
    Manually add/update a market rate
    
    Used to:
    - Override AI-generated rates
    - Input manually surveyed rates
    - Update historical rates
    
    Example:
    {
        "location_id": 1,
        "rate_type": "labour",
        "category": "Skilled Mason",
        "current_rate": 500.00,
        "unit": "per day",
        "source": "MANUAL_INPUT",
        "rate_date": "2026-06-26"
    }
    """
    
    # Validate location
    location = LMCService.get_location_by_id(db, market_rate.location_id)
    if not location:
        raise HTTPException(
            status_code=404,
            detail=f"Location with ID {market_rate.location_id} not found"
        )
    
    # Check if rate already exists for this date
    existing = db.query(MarketRate).filter(
        MarketRate.location_id == market_rate.location_id,
        MarketRate.rate_type == market_rate.rate_type,
        MarketRate.category == market_rate.category,
        MarketRate.rate_date == market_rate.rate_date
    ).first()
    
    if existing:
        # Update existing
        existing.current_rate = market_rate.current_rate
        existing.unit = market_rate.unit
        existing.source = market_rate.source
        existing.notes = market_rate.notes
        db.commit()
        db.refresh(existing)
        return existing
    
    # Create new
    db_rate = MarketRate(**market_rate.dict())
    db.add(db_rate)
    db.commit()
    db.refresh(db_rate)
    
    return db_rate

@router.get("/market-rates/{location_id}", response_model=Dict, tags=["Rates"])
async def get_market_rates_for_location(
    location_id: int,
    rate_date: Optional[date] = Query(None, description="Optional date filter (default: latest)"),
    db: Session = Depends(get_db)
):
    """
    Get all market rates for a location
    
    If rate_date not provided, returns latest rates for each category
    
    Example: /api/market-rates/1?rate_date=2026-06-26
    """
    
    # Validate location
    location = LMCService.get_location_by_id(db, location_id)
    if not location:
        raise HTTPException(
            status_code=404,
            detail=f"Location with ID {location_id} not found"
        )
    
    if rate_date:
        rates_dict = LMCService.get_market_rates_for_date(db, location_id, rate_date)
    else:
        # Get latest rates for each category
        rates_dict = {'labour': {}, 'material': {}, 'machinery': {}}
        
        # Query all unique categories
        categories = db.query(MarketRate.category, MarketRate.rate_type).filter(
            MarketRate.location_id == location_id
        ).distinct().all()
        
        for category, rate_type in categories:
            latest_rate = LMCService.get_latest_market_rate(db, location_id, rate_type, category)
            if latest_rate:
                rates_dict[rate_type][category] = float(latest_rate.current_rate)
    
    return {
        "location_id": location_id,
        "location_name": location.name,
        "rate_date": rate_date or "latest",
        "rates": rates_dict
    }

@router.get("/market-rates/{location_id}/{category}", response_model=MarketRateResponse, tags=["Rates"])
async def get_specific_market_rate(
    location_id: int,
    category: str,
    rate_type: str = Query(..., description="'labour', 'material', or 'machinery'"),
    db: Session = Depends(get_db)
):
    """
    Get the latest market rate for a specific category
    
    Example: /api/market-rates/1/Skilled%20Mason?rate_type=labour
    """
    
    # Validate location
    location = LMCService.get_location_by_id(db, location_id)
    if not location:
        raise HTTPException(
            status_code=404,
            detail=f"Location with ID {location_id} not found"
        )
    
    # Get latest rate
    market_rate = LMCService.get_latest_market_rate(db, location_id, rate_type, category)
    
    if not market_rate:
        raise HTTPException(
            status_code=404,
            detail=f"No market rate found for {category} in {location.name}"
        )
    
    return market_rate
