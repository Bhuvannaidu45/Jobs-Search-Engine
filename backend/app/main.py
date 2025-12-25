"""
FastAPI application entry point.
Main application setup with CORS, routing, and error handling.
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router
from .config import get_settings

# Configure logging to work with uvicorn
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:     %(message)s',
    force=True
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Create FastAPI application
app = FastAPI(
    title="AI Job Matching API",
    description="Intelligent job matching platform powered by AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info("AI Job Matching API starting up...")
    logger.info(f"Model: {settings.model_name}")
    logger.info(f"Max file size: {settings.max_file_size_mb}MB")
    logger.info(f"Max jobs to return: {settings.max_jobs_to_return}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("AI Job Matching API shutting down...")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to AI Job Matching API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
