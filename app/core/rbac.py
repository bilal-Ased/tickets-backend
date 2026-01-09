from fastapi import Depends, HTTPException, status
from app.dependencies.auth import get_current_user
from app.models.database import User

def require_role(role_name: str):
    def dependency(user: User = Depends(get_current_user)) -> User:
        if not user.role or user.role.name != role_name:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {role_name} role"
            )
        return user
    return dependency


def require_permission(permission_name: str):
    def dependency(user: User = Depends(get_current_user)) -> User:
        user_permissions = getattr(user, "permissions", [])

        if permission_name not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing permission: {permission_name}"
            )

        return user
    return dependency