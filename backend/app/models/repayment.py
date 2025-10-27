"""
Payment models for loan repayments
"""

from sqlalchemy import Column, String, DateTime, Integer, Enum, DECIMAL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class PaymentStatus(PyEnum):
    """Payment status enumeration"""
    PENDING = "pending"
    PAID = "paid"
    LATE = "late"
    PARTIAL = "partial"
    OVERDUE = "overdue"


class Repayment(Base):
    """Loan repayment model"""
    __tablename__ = "repayments"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    loan_id = Column(String, ForeignKey("loans.id"), nullable=False)
    
    # Payment details
    payment_number = Column(Integer, nullable=False)
    due_date = Column(DateTime(timezone=True), nullable=False)
    due_amount = Column(DECIMAL(10, 2), nullable=False)
    principal_amount = Column(DECIMAL(10, 2), nullable=False)
    interest_amount = Column(DECIMAL(10, 2), nullable=False)
    fees_amount = Column(DECIMAL(8, 2), default=0)
    
    # Payment status
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    paid_amount = Column(DECIMAL(10, 2), default=0)
    principal_paid = Column(DECIMAL(10, 2), default=0)
    interest_paid = Column(DECIMAL(10, 2), default=0)
    fees_paid = Column(DECIMAL(8, 2), default=0)
    
    # Payment dates
    paid_date = Column(DateTime(timezone=True))
    late_fee = Column(DECIMAL(8, 2), default=0)
    late_fee_paid = Column(DECIMAL(8, 2), default=0)
    
    # Notes
    payment_method = Column(String)
    transaction_id = Column(String)
    notes = Column(Text)
    
    # Relationships
    loan = relationship("Loan", back_populates="repayments")
    
    @property
    def is_overdue(self) -> bool:
        """Check if payment is overdue"""
        from datetime import datetime
        return (datetime.now(self.due_date.tzinfo) > self.due_date and 
                self.status != PaymentStatus.PAID)
    
    @property
    def days_late(self) -> int:
        """Calculate days late"""
        if not self.is_overdue:
            return 0
        from datetime import datetime
        return (datetime.now(self.due_date.tzinfo) - self.due_date).days
    
    @property
    def remaining_amount(self) -> float:
        """Calculate remaining amount to pay"""
        return float(self.due_amount - self.paid_amount)