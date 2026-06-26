"""
AI Pricing Service
Integrates with LLM APIs (OpenAI, Anthropic) for market rate generation
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, date
import os

try:
    from openai import OpenAI, APIError
except ImportError:
    OpenAI = None
    APIError = Exception

try:
    import anthropic
except ImportError:
    anthropic = None

from app.config import settings
from app.schemas import MarketRateGenerationResponse

logger = logging.getLogger(__name__)

class AIMarketPricingService:
    """Service for AI-driven market rate generation"""
    
    @staticmethod
    def generate_market_rates(
        location_name: str,
        labour_types: List[str],
        material_types: List[str],
        equipment_types: List[str],
        manual_overrides: Optional[Dict[str, float]] = None
    ) -> MarketRateGenerationResponse:
        """
        Generate market rates using AI with web search capabilities
        Integrates with OpenAI GPT-4o or Anthropic Claude
        
        Args:
            location_name: Bhutan location (e.g., 'Thimphu', 'Phuentsholing')
            labour_types: List of labour types (e.g., ['Skilled Mason', 'Unskilled Labourer'])
            material_types: List of materials (e.g., ['River Sand m3', 'Cement (OPC 53) bags'])
            equipment_types: List of equipment (e.g., ['Excavator 0.5 cum', 'Concrete Mixer'])
            manual_overrides: Optional dict to override AI-generated rates
        
        Returns:
            MarketRateGenerationResponse with generated rates
        """
        
        try:
            if settings.ai_provider.lower() == "openai":
                return AIMarketPricingService._generate_with_openai(
                    location_name, labour_types, material_types, equipment_types, manual_overrides
                )
            elif settings.ai_provider.lower() == "anthropic":
                return AIMarketPricingService._generate_with_anthropic(
                    location_name, labour_types, material_types, equipment_types, manual_overrides
                )
            else:
                # Fallback to placeholder rates
                return AIMarketPricingService._generate_fallback_rates(
                    location_name, labour_types, material_types, equipment_types
                )
        except Exception as e:
            logger.error(f"Error generating market rates: {str(e)}")
            # Fallback to placeholder rates
            return AIMarketPricingService._generate_fallback_rates(
                location_name, labour_types, material_types, equipment_types
            )
    
    @staticmethod
    def _generate_with_openai(
        location_name: str,
        labour_types: List[str],
        material_types: List[str],
        equipment_types: List[str],
        manual_overrides: Optional[Dict[str, float]] = None
    ) -> MarketRateGenerationResponse:
        """Generate rates using OpenAI GPT-4o"""
        
        if not OpenAI or not settings.openai_api_key:
            logger.warning("OpenAI API key not configured, using fallback rates")
            return AIMarketPricingService._generate_fallback_rates(
                location_name, labour_types, material_types, equipment_types
            )
        
        client = OpenAI(api_key=settings.openai_api_key)
        
        prompt = f"""
        You are a construction cost estimation expert specializing in Bhutan's construction market.
        
        TASK: Generate current market rates for the following construction components in {location_name}, Bhutan.
        
        LABOUR TYPES NEEDED:
        {json.dumps(labour_types, indent=2)}
        
        MATERIAL TYPES NEEDED:
        {json.dumps(material_types, indent=2)}
        
        EQUIPMENT/MACHINERY TYPES NEEDED:
        {json.dumps(equipment_types, indent=2)}
        
        REQUIREMENTS:
        1. Provide daily wage rates for labour in Bhutanese Ngultrum (Nu.)
        2. Provide unit costs for materials (per m3, kg, bag, etc.) in Nu.
        3. Provide daily rental/depreciation rates for equipment in Nu.
        4. Base on actual {location_name} market conditions
        5. Consider local inflation and market dynamics
        6. Provide your sources/reasoning for rates
        
        RESPONSE FORMAT (JSON):
        {{
            "labour_rates": {{"[type]": rate_in_nu, ...}},
            "material_rates": {{"[type]": rate_in_nu, ...}},
            "machinery_rates": {{"[type]": rate_in_nu, ...}},
            "confidence_score": 0.0-1.0,
            "sources": ["source1", "source2", ...],
            "reasoning": "Explanation of rates"
        }}
        """
        
        try:
            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a construction cost expert for Bhutan. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            # Parse response
            response_text = response.choices[0].message.content
            rates_data = json.loads(response_text)
            
            # Merge with manual overrides
            if manual_overrides:
                rates_data['labour_rates'].update({k: v for k, v in manual_overrides.items() if k in labour_types})
                rates_data['material_rates'].update({k: v for k, v in manual_overrides.items() if k in material_types})
                rates_data['machinery_rates'].update({k: v for k, v in manual_overrides.items() if k in equipment_types})
            
            return MarketRateGenerationResponse(
                location_id=0,  # Will be set by router
                rate_date=date.today(),
                labour_rates=rates_data.get('labour_rates', {}),
                material_rates=rates_data.get('material_rates', {}),
                machinery_rates=rates_data.get('machinery_rates', {}),
                ai_confidence_score=rates_data.get('confidence_score', 0.7),
                generated_at=datetime.utcnow()
            )
            
        except APIError as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return AIMarketPricingService._generate_fallback_rates(
                location_name, labour_types, material_types, equipment_types
            )
    
    @staticmethod
    def _generate_with_anthropic(
        location_name: str,
        labour_types: List[str],
        material_types: List[str],
        equipment_types: List[str],
        manual_overrides: Optional[Dict[str, float]] = None
    ) -> MarketRateGenerationResponse:
        """Generate rates using Anthropic Claude"""
        
        if not anthropic or not settings.anthropic_api_key:
            logger.warning("Anthropic API key not configured, using fallback rates")
            return AIMarketPricingService._generate_fallback_rates(
                location_name, labour_types, material_types, equipment_types
            )
        
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        
        prompt = f"""
        You are a construction cost estimation expert specializing in Bhutan's construction market.
        
        TASK: Generate current market rates for the following construction components in {location_name}, Bhutan.
        
        LABOUR TYPES: {', '.join(labour_types)}
        MATERIAL TYPES: {', '.join(material_types)}
        EQUIPMENT TYPES: {', '.join(equipment_types)}
        
        Provide daily wage rates for labour, unit costs for materials, and daily rates for equipment.
        All rates should be in Bhutanese Ngultrum (Nu.).
        
        Respond with ONLY valid JSON in this format:
        {{
            "labour_rates": {{"[type]": rate, ...}},
            "material_rates": {{"[type]": rate, ...}},
            "machinery_rates": {{"[type]": rate, ...}},
            "confidence_score": 0.7,
            "sources": ["source1", "source2"]
        }}
        """
        
        try:
            response = client.messages.create(
                model=settings.anthropic_model,
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            response_text = response.content[0].text
            rates_data = json.loads(response_text)
            
            # Merge with manual overrides
            if manual_overrides:
                rates_data['labour_rates'].update({k: v for k, v in manual_overrides.items() if k in labour_types})
                rates_data['material_rates'].update({k: v for k, v in manual_overrides.items() if k in material_types})
                rates_data['machinery_rates'].update({k: v for k, v in manual_overrides.items() if k in equipment_types})
            
            return MarketRateGenerationResponse(
                location_id=0,
                rate_date=date.today(),
                labour_rates=rates_data.get('labour_rates', {}),
                material_rates=rates_data.get('material_rates', {}),
                machinery_rates=rates_data.get('machinery_rates', {}),
                ai_confidence_score=rates_data.get('confidence_score', 0.7),
                generated_at=datetime.utcnow()
            )
            
        except Exception as e:
            logger.error(f"Anthropic API error: {str(e)}")
            return AIMarketPricingService._generate_fallback_rates(
                location_name, labour_types, material_types, equipment_types
            )
    
    @staticmethod
    def _generate_fallback_rates(
        location_name: str,
        labour_types: List[str],
        material_types: List[str],
        equipment_types: List[str]
    ) -> MarketRateGenerationResponse:
        """
        Generate placeholder/fallback rates for development/demo
        In production, use actual market data sources
        """
        
        # Base rates by location (example data - should be updated)
        location_multipliers = {
            "Thimphu": 1.0,
            "Phuentsholing": 0.95,
            "Gelephu": 0.90,
            "Samdrup Jongkhar": 0.85
        }
        
        multiplier = location_multipliers.get(location_name, 1.0)
        
        # Generate fallback rates
        labour_rates = {
            ltype: round(400 * multiplier + (hash(ltype) % 100)) 
            for ltype in labour_types
        }
        
        material_rates = {
            mtype: round(200 * multiplier + (hash(mtype) % 150))
            for mtype in material_types
        }
        
        machinery_rates = {
            etype: round(1500 * multiplier + (hash(etype) % 500))
            for etype in equipment_types
        }
        
        logger.warning(f"Using fallback rates for {location_name}")
        
        return MarketRateGenerationResponse(
            location_id=0,
            rate_date=date.today(),
            labour_rates=labour_rates,
            material_rates=material_rates,
            machinery_rates=machinery_rates,
            ai_confidence_score=0.5,  # Low confidence for fallback
            generated_at=datetime.utcnow()
        )
