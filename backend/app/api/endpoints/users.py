"""
Users endpoints

Example endpoints for user management.
"""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class User(BaseModel):
    """User model"""

    id: int
    email: str
    full_name: str | None = None
    is_active: bool = True


@router.get("/me", response_model=User)
async def get_current_user():
    """
    Get current user.

    In production, this would:
    1. Extract JWT token from Authorization header
    2. Verify and decode the token
    3. Query database for user
    """
    # Mock response
    return User(id=1, email="user@example.com", full_name="John Doe", is_active=True)


@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int):
    """Get user by ID."""
    # Mock response
    return User(
        id=user_id, email=f"user{user_id}@example.com", full_name=f"User {user_id}", is_active=True
    )
