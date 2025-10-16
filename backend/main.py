"""
FastAPI Backend Application

Main entry point for the API server.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.init_db import init_db
from app.api.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle events for the application.
    Runs on startup and shutdown.
    """
    # Startup
    print(f"🚀 Starting {settings.PROJECT_NAME}")
    print(f"📝 Environment: {settings.ENVIRONMENT}")
    print(
        f"""🔗 Database: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL
                           else 'configured'}"""
    )

    # Initialize database tables
    init_db()

    yield

    # Shutdown
    print("👋 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API for n8n integration",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/api/docs",  # if settings.ENVIRONMENT != "production" else None,
    redoc_url="/api/redoc",  # if settings.ENVIRONMENT != "production" else None,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api")


@app.get("/health")
async def health_check():
    """Health check endpoint for Docker and monitoring."""
    return {"status": "healthy", "environment": settings.ENVIRONMENT, "version": "0.1.0"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs": "/api/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
    )
