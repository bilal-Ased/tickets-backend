import json
import time
from datetime import datetime, timezone
from fastapi import HTTPException

def to_unix_ms(date_str: str, end_of_day: bool = False) -> int:
    formats = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)
            if end_of_day and fmt == "%Y-%m-%d":
                dt = dt.replace(hour=23, minute=59, second=59)
            return int(dt.timestamp() * 1000)
        except ValueError:
            continue
    
    raise HTTPException(400, f"Invalid date format: {date_str}")

def parse_date_string(date_str: str) -> float:
    """Parse various date formats to unix timestamp"""
    if not date_str:
        return None
    
    try:
        ts = float(date_str)
        if ts > 10000000000:
            return ts / 1000
        return ts
    except:
        pass
    
    # Try parsing as date string
    formats = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"]
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.timestamp()
        except:
            continue
    
    return None

def parse_ticket_data(raw_ticket: dict) -> dict:
    """Parse raw ticket data from API or webhook"""
    current_time = time.time()
    
    # Parse created date
    created_ts = parse_date_string(
        raw_ticket.get('created_date') or raw_ticket.get('date_created') or ''
    )
    
    # Calculate age
    age_seconds = None
    if created_ts:
        age_seconds = current_time - created_ts
    
    # Parse closure date
    closure_ts = parse_date_string(raw_ticket.get('ticket_closure_date', ''))
    
    return {
        'ticket_id': str(raw_ticket.get('ticket_id', '')),
        'ticket_number': str(raw_ticket.get('ticket_number', '')),
        'status': str(raw_ticket.get('status', '')),
        'category': str(raw_ticket.get('category', '')),
        'disposition': str(raw_ticket.get('disposition', '')),
        'sub_disposition': str(raw_ticket.get('sub_disposition', '')),
        'location': str(raw_ticket.get('location', '')),
        'created_by': str(raw_ticket.get('created_by', '')),
        'assigned_to': str(raw_ticket.get('assigned_to', '')),
        'customer_name': str(raw_ticket.get('customer_name', '')),
        'customer_email': str(raw_ticket.get('customer_email', '')),
        'customer_phone': str(raw_ticket.get('customer_phone', '')),
        'customer_type': str(raw_ticket.get('customer_type', '')),
        'customer_rating': str(raw_ticket.get('customer_rating', '')),
        'created_date': str(raw_ticket.get('created_date') or raw_ticket.get('date_created', '')),
        'created_date_ts': created_ts,
        'closure_date': str(raw_ticket.get('ticket_closure_date', '')),
        'closure_date_ts': closure_ts,
        'age_seconds': age_seconds,
        'comments': str(raw_ticket.get('comments', ''))[:5000],
        'priority': str(raw_ticket.get('priority', '')),
        'source': str(raw_ticket.get('source', '')),
        'asset_name': str(raw_ticket.get('asset_name', '')),
        'raw_data': json.dumps(raw_ticket)
    }
