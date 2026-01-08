from fastapi import APIRouter, Depends, HTTPException,Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.database import get_db, Company, Ticket
from app.core.utils import parse_ticket_data

router = APIRouter(prefix="/webhook", tags=["webhooks"])

# @router.post("/{company_name}")
# async def receive_ticket_webhook(company_name: str, ticket_data: dict, db: Session = Depends(get_db)):
#     """
#     Webhook endpoint to receive real-time tickets from ticketing system
#     URL: /webhook/{company_name}
#     Example: /webhook/calltronix
#     """
#     try:
#         # Find company (case-insensitive)
#         company = db.query(Company).filter(
#             func.lower(Company.name) == company_name.lower(),
#             Company.is_active == True
#         ).first()
        
#         if not company:
#             raise HTTPException(404, f"Company '{company_name}' not found or inactive")
        
#         # Parse ticket data
#         parsed = parse_ticket_data(ticket_data)
        
#         # Check for duplicates
#         existing = db.query(Ticket).filter(
#             Ticket.company_id == company.id,
#             Ticket.ticket_id == parsed['ticket_id']
#         ).first()
        
#         if existing:
#             return {
#                 "success": True,
#                 "message": "Ticket already exists",
#                 "ticket_id": parsed['ticket_id'],
#                 "action": "skipped"
#             }
        
#         # Create new ticket
#         ticket = Ticket(company_id=company.id, **parsed)
#         db.add(ticket)
#         db.commit()
#         db.refresh(ticket)
        
#         return {
#             "success": True,
#             "message": "Ticket created successfully",
#             "ticket_id": ticket.ticket_id,
#             "ticket_number": ticket.ticket_number,
#             "database_id": ticket.id,
#             "company": company.name,
#             "action": "created"
#         }
    
#     except HTTPException:
#         raise
#     except Exception as e:
#         db.rollback()
#         raise HTTPException(500, f"Webhook processing failed: {str(e)}")




@router.post("/test")
async def test_endpoint(request: Request):
    """
    Simple test endpoint - accepts anything and prints it
    URL: /webhook/test
    """
    body = await request.body()
    print("=" * 50)
    print("Received raw body:")
    print(body.decode('utf-8'))
    print("=" * 50)
    return {"received": body.decode('utf-8')}