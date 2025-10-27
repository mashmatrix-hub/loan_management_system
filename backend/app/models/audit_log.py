"""
Audit log model for compliance and tracking
"""

from sqlalchemy import Column, String, DateTime, Enum, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class ActionType(PyEnum):
    """Audit log action type enumeration"""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    APPROVE = "approve"
    REJECT = "reject"
    DISBURSE = "disburse"
    PAYMENT = "payment"
    DOCUMENT_UPLOAD = "document_upload"
    DOCUMENT_VERIFY = "document_verify"


class AuditLog(Base):
    """Audit log model for compliance and tracking"""
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    
    # Action details
    action = Column(Enum(ActionType), nullable=False)
    entity_type = Column(String, nullable=False)
    entity_id = Column(String)
    
    # Changes
    old_values = Column(JSON)
    new_values = Column(JSON)
    
    # Metadata
    ip_address = Column(String)
    user_agent = Column(Text)
    request_id = Column(String)
    session_id = Column(String)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")