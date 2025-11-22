from sqlalchemy import create_engine, Column, Integer, String, Float, Text, DateTime, Boolean, Index, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import QueuePool
from datetime import datetime
from app.core.config import DATABASE_URL

# For MySQL, ensure the connection string uses pymysql
if DATABASE_URL and "mysql" in DATABASE_URL:
    # Replace mysql:// with mysql+pymysql://
    if not "mysql+pymysql" in DATABASE_URL:
        DATABASE_URL = DATABASE_URL.replace("mysql://", "mysql+pymysql://")

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600,  # Recycle connections after 1 hour
    echo=False  
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Company(Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    api_key = Column(String(500), nullable=False)
    api_url = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    webhook_secret = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Ticket(Base):
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, nullable=False, index=True)
    
    # Core fields
    ticket_id = Column(String(255), nullable=False)
    ticket_number = Column(String(255), index=True)
    status = Column(String(100), index=True)
    category = Column(String(255))
    disposition = Column(String(255))
    sub_disposition = Column(String(255))
    
    # People & location
    location = Column(String(255))
    created_by = Column(String(255))
    assigned_to = Column(String(255))
    
    # Customer info
    customer_name = Column(String(255))
    customer_email = Column(String(255))
    customer_phone = Column(String(100))
    customer_type = Column(String(100))
    customer_rating = Column(String(50))
    
    # Dates
    created_date = Column(String(100))
    created_date_ts = Column(Float, index=True)
    closure_date = Column(String(100))
    closure_date_ts = Column(Float)
    age_seconds = Column(Float)
    
    # Details
    comments = Column(Text)
    priority = Column(String(50))
    source = Column(String(100))
    asset_name = Column(String(255))
    
    # Metadata
    raw_data = Column(Text)
    imported_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_company_ticket', 'company_id', 'ticket_id'),
        Index('idx_company_date', 'company_id', 'created_date_ts'),
        Index('idx_company_status', 'company_id', 'status'),
        UniqueConstraint('company_id', 'ticket_id', name='uq_company_ticket'),
    )

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
