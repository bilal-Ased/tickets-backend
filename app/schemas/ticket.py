from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

class CompanyCreate(BaseModel):
    name: str
    api_key: str
    api_url: str
    webhook_secret: Optional[str] = None

class CompanyResponse(BaseModel):
    id: int
    name: str
    api_url: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class TicketImportRequest(BaseModel):
    company_id: int
    date_start: str
    date_end: Optional[str] = None

class TicketResponse(BaseModel):
    id: int
    company_id: int
    ticket_id: Optional[str]
    ticket_number: Optional[str]
    status: Optional[str]
    category: Optional[str]
    created_by: Optional[str]
    assigned_to: Optional[str]
    created_date: Optional[str]
    age_seconds: Optional[float]
    customer_name: Optional[str]
    customer_email: Optional[str]
    
    class Config:
        from_attributes = True

class TicketStats(BaseModel):
    total: int
    by_status: Dict[str, int]
    by_category: Dict[str, int]
    avg_age_days: Optional[float] = None
