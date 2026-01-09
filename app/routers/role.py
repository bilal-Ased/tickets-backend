from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.models.database import get_db, Role
from app.schemas.roles import RoleCreate, RoleResponse, RoleUpdate
from app.crud.roles import crud_role
from uuid import UUID
from app.core.rbac import require_permission, require_role
from app.dependencies.auth import get_current_user


router = APIRouter(prefix="/roles", tags=["roles"])

@router.post("", response_model=RoleResponse, dependencies=[Depends(require_role("admin"))])
def create_role(role: RoleCreate, db: Session = Depends(get_db)):
    """Create a new role"""
    return crud_role.create_role(db, role)


@router.put("/{role_uid}", response_model=RoleResponse, dependencies=[Depends(require_role("admin"))])
def update_role(role_uid: UUID, role: RoleUpdate, db: Session = Depends(get_current_user)):
    """Update a role"""
    return crud_role.update_role(db, role_uid, role)

@router.get("", response_model=List[RoleResponse], dependencies=[Depends(require_permission("view_roles"))])
def list_roles(db: Session = Depends(get_db)):
    """List all roles"""
    return crud_role.get_all(db)

    
