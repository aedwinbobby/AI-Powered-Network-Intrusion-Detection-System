"""
Dependency injection helpers for FastAPI routes.
"""

from backend.app.database import get_db
from backend.app.core.security import get_current_user, require_role

# Re-export for convenient imports
__all__ = ["get_db", "get_current_user", "require_role"]
