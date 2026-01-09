from pydantic import BaseModel,ConfigDict
from uuid import UUID
from typing import Literal, Optional
from datetime import datetime


class RoleCreate(BaseModel):
    name: str

class RoleUpdate(BaseModel):    
    model_config = ConfigDict(from_attributes=True)
    
    name:Optional[str] = None

class RoleResponse(BaseModel):  
    model_config = ConfigDict(from_attributes=True)

    id: int
    uid: UUID
    name: str
    created_at: datetime
    updated_at: Optional[datetime] = None    