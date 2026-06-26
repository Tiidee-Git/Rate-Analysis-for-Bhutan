"""
FastAPI Backend - Bhutan Rate Analysis System
Main application entry point with routes configuration
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import logging

from app.database import engine, get_db, Base
from app.config import settings
from app.routers import items, rates, analysis
from app.models import Location

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Bhutan Rate Analysis API",
    description="AI-driven tender rate analysis system for Bhutan",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(items.router, prefix="/api", tags=["Items"])
app.include_router(rates.router, prefix="/api", tags=["Rates"])
app.include_router(analysis.router, prefix="/api", tags=["Analysis"])

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "message": "Bhutan Rate Analysis API v1.0.0",
        "status": "operational",
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint with database connectivity
    """
    try:
        # Test database connection
        db.query(Location).first()
        return {
            "status": "healthy",
            "database": "connected",
            "api_version": "1.0.0"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unavailable")

@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info("Bhutan Rate Analysis API starting up...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Database URL: {settings.database_url[:50]}...")

@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Bhutan Rate Analysis API shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )
