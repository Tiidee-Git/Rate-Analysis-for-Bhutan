"""
API Routes for Item Lookup and Search
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.services.lmc_service import LMCService
from app.schemas import (
    ItemLookupRequest, ItemLookupResponse, 
    BSRItemResponse, LocationResponse
)

router = APIRouter()

@router.get("/items/search", response_model=List[BSRItemResponse], tags=["Items"])
async def search_items(
    search_term: str = Query(..., min_length=1, description="Search by item code or description"),
    location_id: Optional[int] = Query(None, description="Optional location filter"),
    db: Session = Depends(get_db)
):
    """
    Search for BSR items by code or description
    
    Example: /api/items/search?search_term=EW-001&location_id=1
    """
    items = LMCService.search_items(db, search_term, location_id)
    
    if not items:
        raise HTTPException(
            status_code=404,
            detail=f"No items found matching '{search_term}'"
        )
    
    return items

@router.get("/items/{item_code}", response_model=ItemLookupResponse, tags=["Items"])
async def get_item_lookup(
    item_code: str,
    location_id: int = Query(..., description="Location ID"),
    db: Session = Depends(get_db)
):
    """
    Get complete item information with LMC coefficients
    
    Returns:
    - Item details (code, description, unit, chapter)
    - Labour components with coefficients
    - Material components with coefficients
    - Machinery components with coefficients
    
    Example: /api/items/EW-001?location_id=1
    """
    item_lookup = LMCService.get_item_lookup(db, item_code, location_id)
    
    if not item_lookup:
        raise HTTPException(
            status_code=404,
            detail=f"Item code '{item_code}' not found"
        )
    
    return item_lookup

@router.get("/items/by-chapter/{chapter}", response_model=List[BSRItemResponse], tags=["Items"])
async def get_items_by_chapter(
    chapter: str,
    location_id: Optional[int] = Query(None, description="Optional location filter"),
    db: Session = Depends(get_db)
):
    """
    Get all items in a specific chapter
    
    Example: /api/items/by-chapter/Earthwork?location_id=1
    """
    items = LMCService.get_items_by_chapter(db, chapter, location_id)
    
    if not items:
        raise HTTPException(
            status_code=404,
            detail=f"No items found in chapter '{chapter}'"
        )
    
    return items

@router.get("/locations", response_model=List[LocationResponse], tags=["Items"])
async def get_all_locations(db: Session = Depends(get_db)):
    """
    Get all available Bhutan locations
    
    Returns locations in Bhutan where rate analysis can be performed:
    - Thimphu (TM) - Western
    - Phuentsholing (PS) - Western
    - Gelephu (GP) - Central
    - Samdrup Jongkhar (SJ) - Eastern
    """
    locations = LMCService.get_all_locations(db)
    
    if not locations:
        raise HTTPException(
            status_code=500,
            detail="No locations configured in database"
        )
    
    return locations

@router.get("/locations/{location_id}", response_model=LocationResponse, tags=["Items"])
async def get_location(location_id: int, db: Session = Depends(get_db)):
    """Get a specific location by ID"""
    location = LMCService.get_location_by_id(db, location_id)
    
    if not location:
        raise HTTPException(
            status_code=404,
            detail=f"Location with ID {location_id} not found"
        )
    
    return location
