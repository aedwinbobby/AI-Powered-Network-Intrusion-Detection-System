"""
User management API endpoints (admin only).
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.core.security import require_role
from backend.app.schemas.auth import UserResponse, UserUpdateRole

router = APIRouter(prefix="/api/users", tags=["User Management"])


@router.get("/", response_model=list[UserResponse])
async def list_users(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    """List all users (admin only)."""
    result = await db.execute(select(User).order_by(User.created_at.desc()))
    users = result.scalars().all()
    return [UserResponse.model_validate(u) for u in users]


@router.put("/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    user_id: int,
    update: UserUpdateRole,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    """Update a user's role (admin only)."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(404, "User not found")

    user.role = update.role
    await db.commit()
    await db.refresh(user)
    return UserResponse.model_validate(user)
