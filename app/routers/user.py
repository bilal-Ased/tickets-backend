from fastapi import APIRouter , Depends ,Path, HTTPException,Query
from sqlalchemy.orm import Session
from app.schemas.user import UserCreate,UserResponse,UserUpdate
from app.models.database import get_db
from app.crud.user import crud_user
from uuid import UUID
from typing import List
from app.core.rbac import require_permission,require_role
from app.dependencies.auth import get_current_user


router = APIRouter(prefix="/users", tags=["users"])

@router.post("", response_model=UserResponse, dependencies=[Depends(require_role("admin"))])
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user"""
    return crud_user.create_user(db, user)

@router.put("/{user_uid}", response_model=List[UserResponse], dependencies=[Depends(require_role("admin"))])
def update_user(user_uid: UUID, user: UserUpdate, db: Session = Depends(get_db)):
    """Update a user"""
    return crud_user.update_user(db, user_uid, user)

@router.get("", response_model=List[UserResponse], dependencies=[Depends(require_permission("view_users"))])
def list_users(db: Session = Depends(get_db)):
    """List all users"""
    return crud_user.get_all(db)

@router.get("/{user_uid}", response_model=UserResponse, dependencies=[Depends(require_permission("view_users"))])
def get_one_user(user_uid: UUID, db: Session = Depends(get_db)):
    """Get a specific user"""
    user = crud_user.get_by_uid(db, user_uid)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user