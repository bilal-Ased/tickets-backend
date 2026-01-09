from pydantic import BaseModel
from typing import Optional,Union,List
from datetime import datetime
from uuid import UUID
from app.schemas.permissions import PermissionResponse
from app.schemas.roles import RoleResponse

class RolePermissionBase(BaseModel):
    role_id:int
    permission_id:int
    
class RolePermissionCreate(BaseModel):
    role_id:int
    permission_id:int


class RolePermissionAssign(BaseModel):
    role_id:int
    permission_id:List[int]

class RolePermissionDeassignOut(BaseModel):
    removed: List[int]
    not_found: List[int]
    detail: str    

class RolePermissionUpdate(RolePermissionBase):
    pass

class RolePermissionResponse(BaseModel):
    id:int
    uid:Union[str,UUID]
    role:RoleResponse = None 
    permission:PermissionResponse = None
    created_at:datetime
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}

