"""
Authentication service: handles login, registration, and user management.
"""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.config import settings
from backend.app.core.security import create_access_token, hash_password, verify_password
from backend.app.models.user import User
from backend.app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from backend.app.utils.logger import get_logger

logger = get_logger(__name__)


async def authenticate_user(db: AsyncSession, login: LoginRequest) -> TokenResponse:
    """Authenticate user and return JWT token."""
    result = await db.execute(
        select(User).where(User.username == login.username)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(login.password, user.hashed_password):
        raise ValueError("Invalid username or password")

    if not user.is_active:
        raise ValueError("Account is disabled")

    # Update last login
    user.last_login = datetime.utcnow()
    await db.commit()

    # Create token
    token = create_access_token(data={"sub": user.username, "role": user.role})

    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user),
    )


async def register_user(db: AsyncSession, reg: RegisterRequest) -> UserResponse:
    """Register a new user."""
    # Check if username exists
    existing = await db.execute(
        select(User).where(
            (User.username == reg.username) | (User.email == reg.email)
        )
    )
    if existing.scalar_one_or_none():
        raise ValueError("Username or email already exists")

    user = User(
        username=reg.username,
        email=reg.email,
        hashed_password=hash_password(reg.password),
        role=reg.role,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    logger.info(f"Registered new user: {user.username} (role: {user.role})")

    return UserResponse.model_validate(user)


async def create_default_admin(db: AsyncSession):
    """Create the default admin user if it doesn't exist."""
    result = await db.execute(
        select(User).where(User.username == settings.DEFAULT_ADMIN_USERNAME)
    )
    if result.scalar_one_or_none() is None:
        admin = User(
            username=settings.DEFAULT_ADMIN_USERNAME,
            email=settings.DEFAULT_ADMIN_EMAIL,
            hashed_password=hash_password(settings.DEFAULT_ADMIN_PASSWORD),
            role="admin",
        )
        db.add(admin)
        await db.commit()
        logger.info(f"Created default admin user: {settings.DEFAULT_ADMIN_USERNAME}")
    else:
        logger.info("Default admin user already exists")
