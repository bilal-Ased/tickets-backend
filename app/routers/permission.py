from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.models.database import get_db, Permission
from app.schemas.permissions import PermissionCreate, PermissionResponse, PermissionUpdate
from app.crud.permissions import crud_permission
from uuid import UUID
from app.core.rbac import require_permission, require_role
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/permissions", tags=["permissions"])

@router.post("",response_model=PermissionResponse, dependencies=[Depends(require_role("admin"))])
def create_permission(permission: PermissionCreate, db: Session = Depends(get_db)):
    """Create a new permission"""
    return crud_permission.create_permission(db, permission)



@router.put("/{permission_uid}", response_model=PermissionResponse, dependencies=[Depends(require_role("admin"))])
def update_permission(permission_uid: UUID, permission: PermissionUpdate, db: Session = Depends(get_db)):
    """Update a permission"""
    return crud_permission.update_permission(db, permission_uid, permission)


@router.get("", response_model=List[PermissionResponse], dependencies=[Depends(require_permission("view_permissions"))])
def list_permissions(db: Session = Depends(get_db)):
    """List all permissions"""
    return crud_permission.get_all(db)
