from sqlalchemy import UUID, create_engine, Column, TIMESTAMP,ForeignKey,Integer, String, Float, Text, DateTime,func,Boolean, Index, UniqueConstraint, JSON
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.orm import relationship
from sqlalchemy.pool import QueuePool
from datetime import datetime,timezone
from app.core.config import DATABASE_URL
import uuid
from contextlib import contextmanager

# For PostgreSQL, ensure the connection string uses psycopg2
if DATABASE_URL and "postgresql" in DATABASE_URL:
    if not "postgresql+psycopg2" in DATABASE_URL and not "postgresql+asyncpg" in DATABASE_URL:
        DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False  
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

def get_db():
    """Database session generator for dependency injection"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def db_connection():
    """Context manager for database session"""
    db = next(get_db())
    try:
        yield db
    finally:
        db.close()







class Company(Base):
    """Company model for multi-tenant support"""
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
    """Ticket model for storing support/service tickets"""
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

class ReportSchedule(Base):
    """Report scheduling configuration for companies"""
    __tablename__ = "report_schedules"
    
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, nullable=False, index=True)
    
    # Report configuration
    report_name = Column(String(255), nullable=False)
    report_type = Column(String(100), nullable=False)  # daily, weekly, monthly, custom
    
    # Schedule configuration
    schedule_type = Column(String(50), nullable=False)  # cron, interval
    cron_expression = Column(String(100), nullable=True)  # For cron-based schedules
    interval_minutes = Column(Integer, nullable=True)  # For interval-based schedules
    
    # Recipients
    recipients = Column(JSON, nullable=False)  # List of email addresses
    cc_recipients = Column(JSON, nullable=True)  # CC recipients
    
    # Report filters (stored as JSON)
    filters = Column(JSON, nullable=True)  # Date ranges, status filters, etc.
    
    # Email configuration
    email_subject = Column(String(500), nullable=False)
    email_body = Column(Text, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True, index=True)
    last_run = Column(DateTime, nullable=True)
    next_run = Column(DateTime, nullable=True, index=True)
    
    # Metadata
    created_by = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_company_active', 'company_id', 'is_active'),
        Index('idx_next_run', 'next_run', 'is_active'),
    )

class ReportExecution(Base):
    """Track report execution history"""
    __tablename__ = "report_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    schedule_id = Column(Integer, nullable=False, index=True)
    company_id = Column(Integer, nullable=False, index=True)
    
    # Execution details
    execution_time = Column(DateTime, default=datetime.utcnow, index=True)
    status = Column(String(50), nullable=False)  # success, failed, processing
    
    # Results
    records_processed = Column(Integer, default=0)
    file_path = Column(String(500), nullable=True)
    file_size = Column(Integer, nullable=True)  # Size in bytes
    
    # Error handling
    error_message = Column(Text, nullable=True)
    
    # Email delivery
    email_sent = Column(Boolean, default=False)
    email_sent_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        Index('idx_schedule_execution', 'schedule_id', 'execution_time'),
        Index('idx_company_execution', 'company_id', 'execution_time'),
    )
    
    # users table 
class User(Base):
        """User model for authentication and authorization"""
        __tablename__ = "users"
        
        id = Column(Integer, primary_key=True, index=True)
        uid=Column(UUID(as_uuid=True),unique=True,default=uuid.uuid4,nullable=False,index=True)
        email = Column(String, unique=True,index=True)
        password = Column(String)
        is_active = Column(Boolean, default=True)
        created_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False) # timezone = True ensures that the column is timezone-aware. # lambda function, ensures that a new timestamp is generated each time a record is created or updated.
        updated_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False)
        role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)

    
        role = relationship("Role", back_populates="users", foreign_keys=[role_id])


class Role(Base):
        """Role model for user roles and permissions"""
        __tablename__ = "roles"
        
        id = Column(Integer, primary_key=True, index=True)
        uid =Column(UUID(as_uuid=True),unique=True,default=uuid.uuid4,nullable=False,index=True)
        name = Column(String, unique=True, index=True)       
        created_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False) # timezone = True ensures that the column is timezone-aware. # lambda function, ensures that a new timestamp is generated each time a record is created or updated.
        updated_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False)

        
        users = relationship("User", back_populates="role", foreign_keys=[User.role_id])
        role_permissions = relationship("RolePermission", back_populates="role")

class Permission(Base):
     """Permission model for defining permissions"""
     __tablename__ = "permissions"

     id = Column(Integer, primary_key=True, index=True)
     uid =Column(UUID(as_uuid=True), unique=True, default=uuid.uuid4, nullable=False, index=True)
     name = Column(String, unique=True, index=True)
     created_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False) # timezone = True ensures that the column is timezone-aware. # lambda function, ensures that a new timestamp is generated each time a record is created or updated.
     updated_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False)

     role_permissions = relationship("RolePermission", back_populates="permission")

class RolePermission(Base):
     """Association table for roles and permissions"""
     __tablename__ = "role_permissions"

     id = Column(Integer, primary_key=True, index=True)
     role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
     permission_id = Column(Integer, ForeignKey("permissions.id"), nullable=False)
     created_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False) # timezone = True ensures that the column is timezone-aware. # lambda function, ensures that a new timestamp is generated each time a record is created or updated.
     updated_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), server_default=func.now(), nullable=False)

     role = relationship("Role", back_populates="role_permissions")
     permission = relationship("Permission", back_populates="role_permissions")









def init_db():
    Base.metadata.create_all(bind=engine)