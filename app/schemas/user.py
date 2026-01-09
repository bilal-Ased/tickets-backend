from pydantic import BaseModel, EmailStr,field_validator,ConfigDict
from uuid import UUID
from typing import Literal, Optional
from app.utils.validators import validate_password
from datetime import datetime
from app.schemas.roles import RoleResponse

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role_id: int

    @field_validator("password")
    def validate_password_field(cls,v:str) -> str:
        return validate_password(v)

class UserUpdate(BaseModel):   
    model_config = ConfigDict(from_attributes=True)

    email: Optional[EmailStr]
    password: Optional[str]
    role_id: Optional[int]

    @field_validator("password")
    def validate_password_field(cls,v:str) -> str:
        return validate_password(v)
    
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uid: UUID
    email: EmailStr
    created_at: datetime
    updated_at: datetime
    is_active:bool
    role: Optional[RoleResponse] = None

    created_at: datetime
    updated_at: Optional[datetime] = None



