"""
API Routes for Rate Analysis
Main endpoint for complete rate analysis workflow
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Dict, List, Optional
from datetime import date
import json
import logging

from app.database import get_db
from app.services.lmc_service import LMCService
from app.services.ai_pricing_service import AIMarketPricingService
from app.services.rate_calculator import RateCalculator
from app.schemas import (
    RateAnalysisRequest, RateAnalysisResponse,
    BatchItemAnalysisRequest, BatchItemAnalysisResponse,
    RateAnalysisHistoryResponse
)
from app.models import RateAnalysis

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/analyze-rate", response_model=RateAnalysisResponse, tags=["Analysis"])
async def analyze_rate(
    request: RateAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Complete rate analysis workflow:
    1. Fetch item details and LMC coefficients
    2. Apply market rates (labour, material, machinery)
    3. Calculate final rate using BSR 2026 formulas
    4. Apply statutory charges and CPOH
    
    Example request:
    {
        "item_code": "CC-001",
        "location_id": 1,
        "labour_rates": {
            "Skilled Concrete Finisher": 500.00,
            "Unskilled Labour": 400.00
        },
        "material_rates": {
            "Cement (OPC 53)": 350.00,
            "River Sand": 500.00
        },
        "machinery_rates": {
            "Concrete Mixer": 1500.00
        },
        "cpoh_percentage": 10.0
    }
    
    Returns: Complete rate analysis with component breakdown
    """
    
    # Get item
    item = LMCService.get_item_by_code(db, request.item_code)
    if not item:
        raise HTTPException(
            status_code=404,
            detail=f"Item code '{request.item_code}' not found"
        )
    
    # Get location
    location = LMCService.get_location_by_id(db, request.location_id)
    if not location:
        raise HTTPException(
            status_code=404,
            detail=f"Location with ID {request.location_id} not found"
        )
    
    # Get LMC components
    labour_comps = LMCService.get_labour_components(db, item.id)
    material_comps = LMCService.get_material_components(db, item.id)
    machinery_comps = LMCService.get_machinery_components(db, item.id)
    
    # Build coefficient-rate tuples for calculator
    labour_components = {}
    for lc in labour_comps:
        rate = request.labour_rates.get(lc.labour_type, 0)
        labour_components[lc.labour_type] = (float(lc.coefficient), rate)
    
    material_components = {}
    for mc in material_comps:
        rate = request.material_rates.get(mc.material_type, 0)
        material_components[mc.material_type] = (float(mc.coefficient), rate)
    
    machinery_components = {}
    for mc in machinery_comps:
        rate = request.machinery_rates.get(mc.equipment_type, 0)
        machinery_components[mc.equipment_type] = (float(mc.coefficient), rate)
    
    # Calculate rate
    analysis = RateCalculator.calculate_rate(
        item_code=request.item_code,
        item_description=item.description,
        location_name=location.name,
        unit=item.unit,
        labour_components=labour_components,
        material_components=material_components,
        machinery_components=machinery_components,
        cpoh_percentage=request.cpoh_percentage
    )
    
    return analysis

@router.post("/rate-analysis/full", response_model=RateAnalysisResponse, tags=["Analysis"])
async def full_rate_analysis(
    item_code: str = Query(..., description="BSR item code"),
    location_id: int = Query(..., description="Location ID"),
    use_ai_pricing: bool = Query(True, description="Use AI to generate market rates"),
    cpoh_percentage: float = Query(10.0, description="Contractor Profit & Overhead %"),
    manual_labour_rates: Optional[Dict[str, float]] = Query(None),
    manual_material_rates: Optional[Dict[str, float]] = Query(None),
    manual_machinery_rates: Optional[Dict[str, float]] = Query(None),
    db: Session = Depends(get_db)
):
    """
    Full automated rate analysis workflow:
    1. Lookup item and LMC coefficients
    2. Generate market rates (AI or manual)
    3. Calculate final analyzed rate
    
    Perfect for the frontend to call with just item_code and location
    """
    
    # Get item
    item = LMCService.get_item_by_code(db, item_code)
    if not item:
        raise HTTPException(
            status_code=404,
            detail=f"Item code '{item_code}' not found"
        )
    
    # Get location
    location = LMCService.get_location_by_id(db, location_id)
    if not location:
        raise HTTPException(
            status_code=404,
            detail=f"Location with ID {location_id} not found"
        )
    
    # Get component types
    components = LMCService.get_component_names(db, item.id)
    
    # Generate or use provided market rates
    if use_ai_pricing:
        market_rates = AIMarketPricingService.generate_market_rates(
            location_name=location.name,
            labour_types=components['labour'],
            material_types=components['material'],
            equipment_types=components['machinery'],
            manual_overrides={
                **(manual_labour_rates or {}),
                **(manual_material_rates or {}),
                **(manual_machinery_rates or {})
            }
        )
        labour_rates = market_rates.labour_rates
        material_rates = market_rates.material_rates
        machinery_rates = market_rates.machinery_rates
    else:
        labour_rates = manual_labour_rates or {}
        material_rates = manual_material_rates or {}
        machinery_rates = manual_machinery_rates or {}
    
    # Ensure all components have rates
    for labour_type in components['labour']:
        if labour_type not in labour_rates:
            labour_rates[labour_type] = 400.0  # Default fallback
    
    for material_type in components['material']:
        if material_type not in material_rates:
            material_rates[material_type] = 500.0  # Default fallback
    
    for equipment_type in components['machinery']:
        if equipment_type not in machinery_rates:
            machinery_rates[equipment_type] = 1500.0  # Default fallback
    
    # Create analysis request
    analysis_request = RateAnalysisRequest(
        item_code=item_code,
        location_id=location_id,
        labour_rates=labour_rates,
        material_rates=material_rates,
        machinery_rates=machinery_rates,
        cpoh_percentage=cpoh_percentage
    )
    
    # Calculate
    analysis = await analyze_rate(analysis_request, db)
    
    # Save to database
    try:
        db_analysis = RateAnalysis(
            item_id=item.id,
            location_id=location_id,
            labour_cost_total=analysis.labour_cost_total,
            material_cost_total=analysis.material_cost_total,
            machinery_cost_total=analysis.machinery_cost_total,
            base_cost_subtotal=analysis.base_cost_subtotal,
            hand_tools_equipment_charge=analysis.statutory_charges.hand_tools_equipment,
            lubrication_maintenance_charge=analysis.statutory_charges.lubrication_maintenance,
            material_wastage_charge=analysis.statutory_charges.material_wastage,
            water_charges=analysis.statutory_charges.water_charges,
            statutory_charges_total=analysis.statutory_charges.total_statutory,
            cpoh_percentage=analysis.cpoh_percentage,
            cpoh_amount=analysis.cpoh_amount,
            final_rate_per_unit=analysis.final_rate_per_unit,
            rate_date=date.today(),
            analysis_details={
                "components": [c.dict() for c in analysis.components],
                "labour_rates": labour_rates,
                "material_rates": material_rates,
                "machinery_rates": machinery_rates
            }
        )
        db.add(db_analysis)
        db.commit()
    except Exception as e:
        logger.error(f"Error saving analysis to database: {str(e)}")
        # Continue even if database save fails
    
    return analysis

@router.post("/batch-analysis", response_model=BatchItemAnalysisResponse, tags=["Analysis"])
async def batch_analyze(
    request: BatchItemAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    Analyze multiple items in batch
    
    Useful for bulk rate analysis of related items
    """
    
    analyses = []
    failed = 0
    
    for item_code in request.item_codes:
        try:
            analysis = await full_rate_analysis(
                item_code=item_code,
                location_id=request.location_id,
                use_ai_pricing=request.use_ai_pricing,
                db=db
            )
            analyses.append(analysis)
        except Exception as e:
            logger.error(f"Failed to analyze {item_code}: {str(e)}")
            failed += 1
    
    from datetime import datetime
    return BatchItemAnalysisResponse(
        total_items=len(request.item_codes),
        successful=len(analyses),
        failed=failed,
        analyses=analyses,
        timestamp=datetime.utcnow()
    )

@router.get("/analysis-history", response_model=List[RateAnalysisHistoryResponse], tags=["Analysis"])
async def get_analysis_history(
    item_code: Optional[str] = Query(None),
    location_id: Optional[int] = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Get historical rate analyses
    
    Can filter by item_code and/or location_id
    """
    
    query = db.query(RateAnalysis)
    
    if item_code:
        item = LMCService.get_item_by_code(db, item_code)
        if item:
            query = query.filter(RateAnalysis.item_id == item.id)
    
    if location_id:
        query = query.filter(RateAnalysis.location_id == location_id)
    
    analyses = query.order_by(RateAnalysis.created_at.desc()).limit(limit).offset(offset).all()
    
    results = []
    for ana in analyses:
        item = db.query(db.models.BSRItem).get(ana.item_id)
        location = db.query(db.models.Location).get(ana.location_id)
        
        results.append(RateAnalysisHistoryResponse(
            id=ana.id,
            item_code=item.item_code if item else "Unknown",
            location_name=location.name if location else "Unknown",
            final_rate_per_unit=float(ana.final_rate_per_unit),
            rate_date=ana.rate_date,
            analysis_details=ana.analysis_details,
            created_at=ana.created_at
        ))
    
    return results

@router.get("/rate-report/{analysis_id}", tags=["Analysis"])
async def get_rate_report(
    analysis_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed rate analysis report in structured format
    Suitable for PDF/Excel export
    """
    
    analysis_record = db.query(RateAnalysis).filter(RateAnalysis.id == analysis_id).first()
    
    if not analysis_record:
        raise HTTPException(
            status_code=404,
            detail=f"Analysis record {analysis_id} not found"
        )
    
    item = db.query(db.models.BSRItem).get(analysis_record.item_id)
    location = db.query(db.models.Location).get(analysis_record.location_id)
    
    # Reconstruct analysis from database record
    analysis = RateAnalysisResponse(
        item_code=item.item_code,
        item_description=item.description,
        location_name=location.name,
        unit=item.unit,
        components=[],
        labour_cost_total=float(analysis_record.labour_cost_total),
        material_cost_total=float(analysis_record.material_cost_total),
        machinery_cost_total=float(analysis_record.machinery_cost_total),
        base_cost_subtotal=float(analysis_record.base_cost_subtotal),
        statutory_charges={
            "hand_tools_equipment": float(analysis_record.hand_tools_equipment_charge),
            "lubrication_maintenance": float(analysis_record.lubrication_maintenance_charge),
            "material_wastage": float(analysis_record.material_wastage_charge),
            "water_charges": float(analysis_record.water_charges),
            "total_statutory": float(analysis_record.statutory_charges_total)
        },
        cpoh_percentage=float(analysis_record.cpoh_percentage),
        cpoh_amount=float(analysis_record.cpoh_amount),
        final_rate_per_unit=float(analysis_record.final_rate_per_unit),
        rate_unit=f"Nu. per {item.unit}",
        analysis_date=analysis_record.rate_date,
        bsr_reference_rate=float(analysis_record.bsr_reference_rate) if analysis_record.bsr_reference_rate else None
    )
    
    report = RateCalculator.generate_rate_breakdown_report(analysis)
    
    return report
