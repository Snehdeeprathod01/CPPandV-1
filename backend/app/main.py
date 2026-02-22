"""
Crime Pattern Prediction & Visualization System — Backend Entry Point
FastAPI application with CORS, MongoDB lifecycle, and route registration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection
from app.routes import crimes, predictions, analytics, chat, auth
from app.models.prediction_model import prediction_model

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: connect DB and load models on start, cleanup on stop."""
    try:
        await connect_to_mongo()
        prediction_model.load_models()
        logger.info("Application startup complete")
    except Exception as e:
        logger.error(f"Startup error: {e}", exc_info=True)
    yield
    await close_mongo_connection()


app = FastAPI(
    title="CrimeWatch AI — Prediction & Visualization API",
    description=(
        "AI-driven crime pattern prediction system with geospatial analytics, "
        "ML-powered hotspot forecasting, and an intelligent command chatbot."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(crimes.router)
app.include_router(predictions.router)
app.include_router(analytics.router)
app.include_router(chat.router)
app.include_router(auth.router)


@app.get("/")
async def root():
    return {
        "name": "CrimeWatch AI",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
        "endpoints": {
            "crimes": "/api/crimes",
            "predictions": "/api/predictions",
            "analytics": "/api/analytics",
            "chat": "/api/chat",
        },
    }


@app.get("/health")
async def health_check():
    from app.database import get_database

    db = get_database()
    db_status = "connected" if db is not None else "disconnected"
    model_status = "loaded" if prediction_model.is_trained else "not_loaded"

    return {
        "status": "healthy",
        "database": db_status,
        "model": model_status,
    }
