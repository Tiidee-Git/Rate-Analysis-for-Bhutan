"""
Rate Calculator Service
Implements BSR 2026 rate calculation formulas and statutory charges
"""

import logging
from typing import Dict, List, Tuple
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from app.config import settings
from app.schemas import (
    RateAnalysisResponse, ComponentBreakdown, StatutoryCharges
)

logger = logging.getLogger(__name__)

class RateCalculator:
    """Service for calculating final analyzed rates per BSR 2026 standards"""
    
    @staticmethod
    def calculate_rate(
        item_code: str,
        item_description: str,
        location_name: str,
        unit: str,
        labour_components: Dict[str, Tuple[float, float]],  # {labour_type: (coefficient, market_rate)}
        material_components: Dict[str, Tuple[float, float]],  # {material_type: (coefficient, market_rate)}
        machinery_components: Dict[str, Tuple[float, float]],  # {equipment_type: (coefficient, market_rate)}
        cpoh_percentage: float = None,
        bsr_reference_rate: float = None
    ) -> RateAnalysisResponse:
        """
        Calculate final analyzed rate using BSR 2026 formula:
        
        TOTAL RATE = (Labour Cost + Material Cost + Machinery Cost + Statutory Charges) × (1 + CPOH%)
        
        Where:
        - Labour Cost = Sum(Labour Coefficient × Daily Wage Rate)
        - Material Cost = Sum(Material Coefficient × Unit Material Cost)
        - Machinery Cost = Sum(Machinery Coefficient × Daily Equipment Rate)
        
        Statutory Charges (as per BSR 2026 Preface):
        - Hand Tools & Equipment: 5% on labour
        - Lubrication & Maintenance: 5% on machinery
        - Material Wastage: 5% on materials
        - Water Charges: 1% on base cost
        - CPOH: 10% on total (default, configurable)
        """
        
        if cpoh_percentage is None:
            cpoh_percentage = settings.cpoh_percentage
        
        components = []
        
        # === LABOUR COST CALCULATION ===
        labour_cost_total = Decimal(0)
        for labour_type, (coefficient, market_rate) in labour_components.items():
            component_cost = Decimal(str(coefficient)) * Decimal(str(market_rate))
            labour_cost_total += component_cost
            
            components.append(ComponentBreakdown(
                component_name=labour_type,
                component_type="labour",
                coefficient=float(coefficient),
                unit_rate=float(market_rate),
                total_cost=float(component_cost),
                notes=f"Daily wage rate for {labour_type}"
            ))
        
        # === MATERIAL COST CALCULATION ===
        material_cost_total = Decimal(0)
        for material_type, (coefficient, market_rate) in material_components.items():
            component_cost = Decimal(str(coefficient)) * Decimal(str(market_rate))
            material_cost_total += component_cost
            
            components.append(ComponentBreakdown(
                component_name=material_type,
                component_type="material",
                coefficient=float(coefficient),
                unit_rate=float(market_rate),
                total_cost=float(component_cost),
                notes=f"Unit cost for {material_type}"
            ))
        
        # === MACHINERY COST CALCULATION ===
        machinery_cost_total = Decimal(0)
        for equipment_type, (coefficient, market_rate) in machinery_components.items():
            component_cost = Decimal(str(coefficient)) * Decimal(str(market_rate))
            machinery_cost_total += component_cost
            
            components.append(ComponentBreakdown(
                component_name=equipment_type,
                component_type="machinery",
                coefficient=float(coefficient),
                unit_rate=float(market_rate),
                total_cost=float(component_cost),
                notes=f"Daily rental/depreciation rate for {equipment_type}"
            ))
        
        # === BASE COST SUBTOTAL ===
        base_cost_subtotal = labour_cost_total + material_cost_total + machinery_cost_total
        
        # === STATUTORY CHARGES (BSR 2026) ===
        hand_tools_equipment = (labour_cost_total * Decimal(settings.hand_tools_equipment_percentage)) / Decimal(100)
        lubrication_maintenance = (machinery_cost_total * Decimal(settings.lubrication_maintenance_percentage)) / Decimal(100)
        material_wastage = (material_cost_total * Decimal(settings.material_wastage_percentage)) / Decimal(100)
        water_charges = (base_cost_subtotal * Decimal(settings.water_charges_percentage)) / Decimal(100)
        
        statutory_charges_total = hand_tools_equipment + lubrication_maintenance + material_wastage + water_charges
        
        statutory_charges = StatutoryCharges(
            hand_tools_equipment=float(hand_tools_equipment),
            lubrication_maintenance=float(lubrication_maintenance),
            material_wastage=float(material_wastage),
            water_charges=float(water_charges),
            total_statutory=float(statutory_charges_total)
        )
        
        # === SUBTOTAL WITH STATUTORY CHARGES ===
        subtotal_with_statutory = base_cost_subtotal + statutory_charges_total
        
        # === CONTRACTOR PROFIT & OVERHEAD (CPOH) ===
        cpoh_amount = (subtotal_with_statutory * Decimal(cpoh_percentage)) / Decimal(100)
        
        # === FINAL RATE ===
        final_rate = subtotal_with_statutory + cpoh_amount
        
        # Round to 2 decimal places (Ngultrum cents)
        final_rate = final_rate.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        # Calculate variance from BSR reference (if available)
        variance_percentage = None
        if bsr_reference_rate:
            variance = ((final_rate - Decimal(str(bsr_reference_rate))) / Decimal(str(bsr_reference_rate))) * 100
            variance_percentage = float(variance.quantize(Decimal('0.01')))
        
        return RateAnalysisResponse(
            item_code=item_code,
            item_description=item_description,
            location_name=location_name,
            unit=unit,
            components=components,
            labour_cost_total=float(labour_cost_total),
            material_cost_total=float(material_cost_total),
            machinery_cost_total=float(machinery_cost_total),
            base_cost_subtotal=float(base_cost_subtotal),
            statutory_charges=statutory_charges,
            cpoh_percentage=cpoh_percentage,
            cpoh_amount=float(cpoh_amount),
            final_rate_per_unit=float(final_rate),
            rate_unit=f"Nu. per {unit}",
            analysis_date=date.today(),
            bsr_reference_rate=bsr_reference_rate,
            variance_from_bsr=variance_percentage
        )
    
    @staticmethod
    def batch_calculate(
        calculations: List[Dict]
    ) -> List[RateAnalysisResponse]:
        """
        Perform batch rate calculations
        Each item in calculations should contain all parameters for calculate_rate()
        """
        results = []
        for calc_params in calculations:
            try:
                result = RateCalculator.calculate_rate(**calc_params)
                results.append(result)
            except Exception as e:
                logger.error(f"Error calculating rate for {calc_params.get('item_code')}: {str(e)}")
                continue
        
        return results
    
    @staticmethod
    def generate_rate_breakdown_report(
        analysis: RateAnalysisResponse
    ) -> Dict:
        """
        Generate a detailed breakdown report for the rate analysis
        Useful for PDF/Excel export
        """
        
        return {
            "header": {
                "title": "BSR 2026 Rate Analysis Report",
                "item_code": analysis.item_code,
                "item_description": analysis.item_description,
                "location": analysis.location_name,
                "unit": analysis.unit,
                "analysis_date": str(analysis.analysis_date),
            },
            "component_breakdown": [
                {
                    "name": comp.component_name,
                    "type": comp.component_type,
                    "coefficient": comp.coefficient,
                    "unit_rate": comp.unit_rate,
                    "total_cost": comp.total_cost,
                    "notes": comp.notes
                }
                for comp in analysis.components
            ],
            "cost_summary": {
                "labour_cost_total": analysis.labour_cost_total,
                "material_cost_total": analysis.material_cost_total,
                "machinery_cost_total": analysis.machinery_cost_total,
                "base_cost_subtotal": analysis.base_cost_subtotal,
            },
            "statutory_charges": {
                "hand_tools_equipment": f"{analysis.statutory_charges.hand_tools_equipment:.2f} (5% on labour)",
                "lubrication_maintenance": f"{analysis.statutory_charges.lubrication_maintenance:.2f} (5% on machinery)",
                "material_wastage": f"{analysis.statutory_charges.material_wastage:.2f} (5% on materials)",
                "water_charges": f"{analysis.statutory_charges.water_charges:.2f} (1% on base)",
                "total_statutory": analysis.statutory_charges.total_statutory,
            },
            "profit_overhead": {
                "cpoh_percentage": f"{analysis.cpoh_percentage}%",
                "cpoh_amount": analysis.cpoh_amount,
            },
            "final_rate": {
                "rate_per_unit": analysis.final_rate_per_unit,
                "rate_unit": analysis.rate_unit,
                "bsr_reference_rate": analysis.bsr_reference_rate,
                "variance_from_bsr_percent": analysis.variance_from_bsr,
            },
            "formula_breakdown": {
                "step_1": "Labour Cost = Sum of (Coefficient × Daily Wage Rate)",
                "step_2": "Material Cost = Sum of (Coefficient × Unit Material Cost)",
                "step_3": "Machinery Cost = Sum of (Coefficient × Equipment Rental Rate)",
                "step_4": "Base Cost = Labour + Material + Machinery",
                "step_5": "Statutory Charges = Hand Tools (5% labour) + Lubrication (5% machinery) + Wastage (5% material) + Water (1% base)",
                "step_6": "Subtotal = Base Cost + Statutory Charges",
                "step_7": "CPOH = 10% of Subtotal",
                "step_8": "FINAL RATE = Subtotal + CPOH",
            }
        }
