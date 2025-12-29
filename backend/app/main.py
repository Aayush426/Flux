from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import cost
from app.core.config import settings
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Flux - DevOps Cost Optimizer",
    description="Production-grade cost and efficiency optimization platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(','),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(cost.router, prefix="/api")


@app.get("/api")
async def root():
    return {
        "message": "Flux Backend API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.on_event("startup")
async def startup_event():
    logger.info("Flux backend starting up...")
    logger.info(f"ML model path: {settings.ML_MODEL_PATH}")
    logger.info(f"ML enabled: {settings.ML_ENABLED}")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Flux backend shutting down...")
