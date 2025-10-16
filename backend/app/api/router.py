"""
API v1 Router

Aggregates all v1 endpoints.
"""

from fastapi import APIRouter

from app.api.endpoints import items, users, n8n_integration

# Create main API router
api_router = APIRouter()

# Include endpoint routers
api_router.include_router(items.router, prefix="/items", tags=["items"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(n8n_integration.router, prefix="/n8n", tags=["n8n"])
