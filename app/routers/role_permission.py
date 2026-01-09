from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.models.database import get_db, RolePermission
from app.schemas.role_permission import RolePermissionCreate, RolePermissionResponse, RolePermissionUpdate
from app.crud.role_permission import crud_role_permission
from uuid import UUID
from app.core.rbac import require_permission, require_role
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/role-permissions", tags=["role-permissions"])

@router.post("", response_model=RolePermissionResponse, dependencies=[Depends(require_role("admin"))])
def create_role_permission(role_permission: RolePermissionCreate, db: Session = Depends(get_db)):
    """Create a new role-permission association"""
    return crud_role_permission.create_role_permission(db, role_permission)


@router.put("/{role_permission_uid}", response_model=RolePermissionResponse, dependencies=[Depends(require_role("admin"))])
def update_role_permission(role_permission_uid: UUID, role_permission: RolePermissionUpdate, db: Session = Depends(get_db)):
    """Update a role-permission association"""
    return crud_role_permission.update_role_permission(db, role_permission_uid, role_permission)

@router.get("", response_model=List[RolePermissionResponse], dependencies=[Depends(require_permission("view_role_permissions"))])
def list_role_permissions(db: Session = Depends(get_db)):
    """List all role-permission associations"""
    return crud_role_permission.get_all(db) 

@router.get("/{role_permission_uid}", response_model=RolePermissionResponse, dependencies=[Depends(require_permission("view_role_permissions"))])
def get_role_permission(role_permission_uid: UUID, db: Session = Depends(get_db)):
    """Get a specific role-permission association"""
    role_permission = crud_role_permission.get_by_uid(db, role_permission_uid)
    if not role_permission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role-Permission association not found")
    return role_permission

