"""
LMC (Labour, Material, Coefficients) Service
Handles retrieval and management of LMC data from database
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Dict, Optional, Tuple
from datetime import date
import logging

from app.models import (
    BSRItem, LMCLabour, LMCMaterial, LMCMachinery, 
    Location, MarketRate
)
from app.schemas import (
    LMCLabourResponse, LMCMaterialResponse, LMCMachineryResponse,
    ItemLookupResponse, BSRItemResponse
)

logger = logging.getLogger(__name__)

class LMCService:
    """Service for managing Labour, Material, and Machinery Coefficients"""
    
    @staticmethod
    def get_item_by_code(db: Session, item_code: str, location_id: Optional[int] = None) -> Optional[BSRItem]:
        """
        Retrieve a BSR item by item code
        """
        query = db.query(BSRItem).filter(
            and_(
                BSRItem.item_code == item_code,
                BSRItem.is_active == True
            )
        )
        if location_id:
            query = query.filter(BSRItem.location_id == location_id)
        
        item = query.first()
        if not item:
            logger.warning(f"Item code {item_code} not found")
        return item
    
    @staticmethod
    def get_item_lookup(db: Session, item_code: str, location_id: int) -> Optional[ItemLookupResponse]:
        """
        Get complete item lookup including LMC components
        Returns all labour, material, and machinery components for an item
        """
        item = LMCService.get_item_by_code(db, item_code)
        if not item:
            return None
        
        # Fetch all components
        labour_components = db.query(LMCLabour).filter(
            LMCLabour.item_id == item.id
        ).all()
        
        material_components = db.query(LMCMaterial).filter(
            LMCMaterial.item_id == item.id
        ).all()
        
        machinery_components = db.query(LMCMachinery).filter(
            LMCMachinery.item_id == item.id
        ).all()
        
        # Convert to response models
        item_response = BSRItemResponse.from_orm(item)
        labour_responses = [LMCLabourResponse.from_orm(l) for l in labour_components]
        material_responses = [LMCMaterialResponse.from_orm(m) for m in material_components]
        machinery_responses = [LMCMachineryResponse.from_orm(m) for m in machinery_components]
        
        return ItemLookupResponse(
            item=item_response,
            labour_components=labour_responses,
            material_components=material_responses,
            machinery_components=machinery_responses
        )
    
    @staticmethod
    def get_labour_components(db: Session, item_id: int) -> List[LMCLabour]:
        """Get all labour components for an item"""
        return db.query(LMCLabour).filter(LMCLabour.item_id == item_id).all()
    
    @staticmethod
    def get_material_components(db: Session, item_id: int) -> List[LMCMaterial]:
        """Get all material components for an item"""
        return db.query(LMCMaterial).filter(LMCMaterial.item_id == item_id).all()
    
    @staticmethod
    def get_machinery_components(db: Session, item_id: int) -> List[LMCMachinery]:
        """Get all machinery components for an item"""
        return db.query(LMCMachinery).filter(LMCMachinery.item_id == item_id).all()
    
    @staticmethod
    def get_location_by_id(db: Session, location_id: int) -> Optional[Location]:
        """Get location by ID"""
        return db.query(Location).filter(Location.id == location_id).first()
    
    @staticmethod
    def get_location_by_code(db: Session, location_code: str) -> Optional[Location]:
        """Get location by code (e.g., 'TM' for Thimphu)"""
        return db.query(Location).filter(Location.code == location_code).first()
    
    @staticmethod
    def get_all_locations(db: Session) -> List[Location]:
        """Get all active locations"""
        return db.query(Location).filter(Location.is_active == True).all()
    
    @staticmethod
    def get_latest_market_rate(
        db: Session, 
        location_id: int, 
        rate_type: str,  # 'labour', 'material', 'machinery'
        category: str
    ) -> Optional[MarketRate]:
        """
        Get the latest market rate for a specific category
        rate_type: 'labour', 'material', or 'machinery'
        category: labour type, material type, or equipment type
        """
        market_rate = db.query(MarketRate).filter(
            and_(
                MarketRate.location_id == location_id,
                MarketRate.rate_type == rate_type,
                MarketRate.category == category
            )
        ).order_by(MarketRate.rate_date.desc()).first()
        
        return market_rate
    
    @staticmethod
    def get_market_rates_for_date(
        db: Session,
        location_id: int,
        rate_date: date
    ) -> Dict[str, Dict[str, float]]:
        """
        Get all market rates for a specific location and date
        Returns: {
            'labour': {'labour_type': rate, ...},
            'material': {'material_type': rate, ...},
            'machinery': {'equipment_type': rate, ...}
        }
        """
        rates = db.query(MarketRate).filter(
            and_(
                MarketRate.location_id == location_id,
                MarketRate.rate_date == rate_date
            )
        ).all()
        
        result = {'labour': {}, 'material': {}, 'machinery': {}}
        for rate in rates:
            result[rate.rate_type][rate.category] = float(rate.current_rate)
        
        return result
    
    @staticmethod
    def search_items(db: Session, search_term: str, location_id: Optional[int] = None) -> List[BSRItem]:
        """
        Search for items by code or description
        """
        query = db.query(BSRItem).filter(
            BSRItem.is_active == True
        ).filter(
            (BSRItem.item_code.ilike(f"%{search_term}%")) |
            (BSRItem.description.ilike(f"%{search_term}%"))
        )
        
        if location_id:
            query = query.filter(BSRItem.location_id == location_id)
        
        return query.limit(10).all()
    
    @staticmethod
    def get_items_by_chapter(db: Session, chapter: str, location_id: Optional[int] = None) -> List[BSRItem]:
        """Get all items in a specific chapter"""
        query = db.query(BSRItem).filter(
            and_(
                BSRItem.chapter == chapter,
                BSRItem.is_active == True
            )
        )
        
        if location_id:
            query = query.filter(BSRItem.location_id == location_id)
        
        return query.all()
    
    @staticmethod
    def get_component_names(db: Session, item_id: int) -> Dict[str, List[str]]:
        """
        Get all unique component names for an item
        Used for AI pricing system to know what rates to fetch
        """
        labour_types = [l.labour_type for l in db.query(LMCLabour).filter(LMCLabour.item_id == item_id).all()]
        material_types = [m.material_type for m in db.query(LMCMaterial).filter(LMCMaterial.item_id == item_id).all()]
        equipment_types = [m.equipment_type for m in db.query(LMCMachinery).filter(LMCMachinery.item_id == item_id).all()]
        
        return {
            'labour': labour_types,
            'material': material_types,
            'machinery': equipment_types
        }
