import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import get_settings
from app.models.database import engine, Base
from app.models.models import Video, Comment, VideoAnalytics, ModeratorAction, LivestreamSession, LiveChatMessage, LiveModerationEvent
from app.routers import videos, predictions, analytics, livestream
from app.services.prediction_service import PredictionService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Get settings
settings = get_settings()

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created/verified")

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.VERSION,
    debug=settings.DEBUG,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Handle rate limit exceeded."""
    return JSONResponse(
        status_code=429,
        content={"detail": "Rate limit exceeded. Please try again later."}
    )


# Load model on startup
@app.on_event("startup")
async def startup_event():
    """Load ML model on application startup."""
    try:
        logger.info("Loading ML model...")
        PredictionService.load_model()
        logger.info("ML model loaded successfully")
    except Exception as e:
        logger.error(f"Failed to load model: {str(e)}")
        logger.warning("Application will continue, but predictions will fail")


# Include routers
app.include_router(videos.router)
app.include_router(predictions.router)
app.include_router(analytics.router)
app.include_router(livestream.router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint providing API information."""
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "description": settings.PROJECT_DESCRIPTION,
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
    }


@app.get("/api/v1")
async def api_root():
    """API root endpoint."""
    return {
        "message": "JUDOL Comment Guard API",
        "version": settings.VERSION,
        "endpoints": {
            "videos": "/api/v1/videos",
            "predictions": "/api/v1/predictions",
            "analytics": "/api/v1/analytics",
            "model_info": "/api/v1/model-info",
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
