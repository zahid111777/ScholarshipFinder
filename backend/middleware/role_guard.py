from functools import wraps
from fastapi import HTTPException, status
from models.user import User


def require_role(allowed_roles: list):
    """Dependency factory that checks if the current user has one of the allowed roles."""
    def role_checker(current_user: User):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resource",
            )
        return current_user
    return role_checker


def admin_required(current_user: User):
    """Dependency: require admin role."""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user
