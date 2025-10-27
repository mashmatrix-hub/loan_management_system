"""
Notification model for user notifications
"""

from sqlalchemy import Column, String, Boolean, DateTime, Enum, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class NotificationType(PyEnum):
    """Notification type enumeration"""
    LOAN_APPLICATION = "loan_application"
    LOAN_APPROVED = "loan_approved"
    LOAN_REJECTED = "loan_rejected"
    PAYMENT_DUE = "payment_due"
    PAYMENT_RECEIVED = "payment_received"
    LOAN_DISBURSED = "loan_disbursed"
    DOCUMENT_REQUIRED = "document_required"
    SYSTEM_ALERT = "system_alert"
    GENERAL = "general"


class Notification(Base):
    """Notification model"""
    __tablename__ = "notifications"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Notification content
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(Enum(NotificationType), nullable=False)
    
    # Status
    is_read = Column(Boolean, default=False)
    is_sent = Column(Boolean, default=False)
    read_at = Column(DateTime(timezone=True))
    sent_at = Column(DateTime(timezone=True))
    
    # Additional data
    related_entity_type = Column(String)  # "loan", "document", etc.
    related_entity_id = Column(String)
    action_url = Column(String)
    
    # Dates
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="notifications")