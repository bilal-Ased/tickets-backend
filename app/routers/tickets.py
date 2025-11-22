from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
import time
import httpx

from app.models.database import get_db, Company, Ticket
from app.schemas.ticket import TicketImportRequest, TicketResponse, TicketStats
from app.core.utils import to_unix_ms, parse_ticket_data
from app.core.config import API_TIMEOUT, BATCH_SIZE

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.post("/import")
async def import_tickets(request: TicketImportRequest, db: Session = Depends(get_db)):
    """Fetch tickets from external API and import to database"""
    
    company = db.query(Company).filter(Company.id == request.company_id).first()
    if not company:
        raise HTTPException(404, "Company not found")
    
    date_start_unix = to_unix_ms(request.date_start, end_of_day=False)
    date_end_unix = to_unix_ms(request.date_end, end_of_day=True) if request.date_end else ""
    
    payload = {
        "API": company.api_key,
        "module": "Helpdesk",
        "date_start": str(date_start_unix),
        "date_end": str(date_end_unix),
        "ticket_id": "",
        "location": "",
        "status": "",
        "source": "",
        "category": "",
        "disposition": "",
        "sub_disposition": "",
        "comments": "",
        "created_by": "",
        "assigned_to": "",
        "asset_name": ""
    }
    
    start_time = time.time()
    try:
        async with httpx.AsyncClient(timeout=API_TIMEOUT) as client:
            response = await client.post(company.api_url, json=payload)
            
            if response.status_code != 200:
                raise HTTPException(500, f"API error: {response.status_code}")
            
            data = response.json()
            
            if not data:
                return {
                    "success": True,
                    "message": "No tickets found",
                    "tickets_imported": 0,
                    "processing_time": round(time.time() - start_time, 2)
                }
            
            tickets_saved = 0
            batch = []
            
            for raw_ticket in data:
                try:
                    parsed = parse_ticket_data(raw_ticket)
                    ticket = Ticket(company_id=company.id, **parsed)
                    batch.append(ticket)
                    
                    if len(batch) >= BATCH_SIZE:
                        db.bulk_save_objects(batch)
                        db.commit()
                        tickets_saved += len(batch)
                        batch = []
                
                except Exception as e:
                    print(f"Error parsing ticket: {e}")
                    continue
            
            if batch:
                db.bulk_save_objects(batch)
                db.commit()
                tickets_saved += len(batch)
            
            return {
                "success": True,
                "message": f"Imported {tickets_saved} tickets",
                "tickets_imported": tickets_saved,
                "processing_time": round(time.time() - start_time, 2)
            }
    
    except httpx.TimeoutException:
        raise HTTPException(408, "API request timed out")
    except Exception as e:
        raise HTTPException(500, f"Import failed: {str(e)}")

@router.get("", response_model=List[TicketResponse])
def list_tickets(
    company_id: Optional[int] = None,
    status: Optional[str] = None,
    category: Optional[str] = None,
    created_by: Optional[str] = None,
    assigned_to: Optional[str] = None,
    date_start: Optional[str] = None,
    date_end: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Query tickets with filters"""
    q = db.query(Ticket)
    
    if company_id:
        q = q.filter(Ticket.company_id == company_id)
    if status:
        q = q.filter(Ticket.status == status)
    if category:
        q = q.filter(Ticket.category == category)
    if created_by:
        q = q.filter(Ticket.created_by == created_by)
    if assigned_to:
        q = q.filter(Ticket.assigned_to == assigned_to)
    
    if date_start:
        start_ts = to_unix_ms(date_start) / 1000
        q = q.filter(Ticket.created_date_ts >= start_ts)
    if date_end:
        end_ts = to_unix_ms(date_end, end_of_day=True) / 1000
        q = q.filter(Ticket.created_date_ts <= end_ts)
    
    if search:
        pattern = f"%{search}%"
        q = q.filter(
            (Ticket.ticket_id.ilike(pattern)) |
            (Ticket.ticket_number.ilike(pattern)) |
            (Ticket.comments.ilike(pattern))
        )
    
    return q.order_by(Ticket.created_date_ts.desc()).offset(offset).limit(limit).all()

@router.get("/stats", response_model=TicketStats)
def get_ticket_stats(
    company_id: Optional[int] = None,
    date_start: Optional[str] = None,
    date_end: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get ticket statistics"""
    q = db.query(Ticket)
    
    if company_id:
        q = q.filter(Ticket.company_id == company_id)
    
    if date_start:
        start_ts = to_unix_ms(date_start) / 1000
        q = q.filter(Ticket.created_date_ts >= start_ts)
    if date_end:
        end_ts = to_unix_ms(date_end, end_of_day=True) / 1000
        q = q.filter(Ticket.created_date_ts <= end_ts)
    
    tickets = q.all()
    
    if not tickets:
        return TicketStats(total=0, by_status={}, by_category={})
    
    by_status = {}
    by_category = {}
    ages = []
    
    for ticket in tickets:
        if ticket.status:
            by_status[ticket.status] = by_status.get(ticket.status, 0) + 1
        
        if ticket.category:
            by_category[ticket.category] = by_category.get(ticket.category, 0) + 1
        
        if ticket.age_seconds:
            ages.append(ticket.age_seconds)
    
    avg_age_days = (sum(ages) / len(ages) / 86400) if ages else None
    
    return TicketStats(
        total=len(tickets),
        by_status=by_status,
        by_category=by_category,
        avg_age_days=round(avg_age_days, 2) if avg_age_days else None
    )

@router.get("/{ticket_id}", response_model=TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Get a specific ticket"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    return ticket

@router.delete("")
def delete_tickets(
    company_id: int,
    date_before: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Delete tickets (optionally before a date)"""
    q = db.query(Ticket).filter(Ticket.company_id == company_id)
    
    if date_before:
        date_ts = to_unix_ms(date_before) / 1000
        q = q.filter(Ticket.created_date_ts < date_ts)
    
    count = q.count()
    q.delete(synchronize_session=False)
    db.commit()
    
    return {"success": True, "deleted": count}
