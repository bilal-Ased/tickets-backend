from pydantic import BaseModel,ConfigDict
from uuid import UUID
from typing import Literal, Optional
from datetime import datetime


class PermissionCreate(BaseModel):
    name: str

class PermissionUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    name:Optional[str] = None

class PermissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uid: UUID
    name: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    