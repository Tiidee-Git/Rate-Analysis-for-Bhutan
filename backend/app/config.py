"""
Configuration management for the application
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Configuration
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", 8000))
    debug: bool = os.getenv("DEBUG", "True") == "True"
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    # Database Configuration
    database_url: str = os.getenv(
        "DATABASE_URL", 
        "sqlite:///./rate_analysis.db"
    )
    database_echo: bool = os.getenv("DATABASE_ECHO", "False") == "True"
    
    # AI/LLM Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-3-opus-20240229")
    ai_provider: str = os.getenv("AI_PROVIDER", "openai")
    
    # Market Data Configuration
    enable_web_search: bool = os.getenv("ENABLE_WEB_SEARCH", "True") == "True"
    market_data_cache_hours: int = int(os.getenv("MARKET_DATA_CACHE_HOURS", 24))
    
    # Rate Calculation Constants (BSR 2026)
    hand_tools_equipment_percentage: float = 5.0  # 5% on labour
    lubrication_maintenance_percentage: float = 5.0  # 5% on machinery
    material_wastage_percentage: float = 5.0  # 5% on materials
    water_charges_percentage: float = 1.0  # 1% on base cost
    cpoh_percentage: float = 10.0  # 10% Contractor Profit & Overhead
    
    # Bhutan Locations
    bhutan_locations: list = [
        {"name": "Thimphu", "code": "TM", "region": "Western"},
        {"name": "Phuentsholing", "code": "PS", "region": "Western"},
        {"name": "Gelephu", "code": "GP", "region": "Central"},
        {"name": "Samdrup Jongkhar", "code": "SJ", "region": "Eastern"},
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings() -> Settings:
    """
    Get settings instance with caching
    Ensures only one settings object is created throughout app lifetime
    """
    return Settings()

settings = get_settings()
