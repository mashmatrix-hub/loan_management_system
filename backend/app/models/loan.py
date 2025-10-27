"""
Loan models for loan management
"""

from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, Text, Enum, ForeignKey, JSON, DECIMAL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class LoanStatus(PyEnum):
    """Loan status enumeration"""
    DRAFT = "draft"
    PENDING = "pending"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    DISBURSED = "disbursed"
    ACTIVE = "active"
    COMPLETED = "completed"
    DEFAULTED = "defaulted"
    CLOSED = "closed"


class LoanType(PyEnum):
    """Loan type enumeration"""
    BUSINESS = "business"
    EQUIPMENT = "equipment"
    REAL_ESTATE = "real_estate"
    WORKING_CAPITAL = "working_capital"
    STARTUP = "startup"
    BRIDGE = "bridge"


class Loan(Base):
    """Loan application and management model"""
    __tablename__ = "loans"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    loan_product_id = Column(String, ForeignKey("loan_products.id"), nullable=False)
    
    # Loan details
    loan_number = Column(String, unique=True, index=True, nullable=False)
    principal_amount = Column(DECIMAL(12, 2), nullable=False)
    interest_rate = Column(DECIMAL(5, 4), nullable=False)
    loan_term_months = Column(Integer, nullable=False)
    loan_type = Column(Enum(LoanType), nullable=False)
    status = Column(Enum(LoanStatus), default=LoanStatus.DRAFT)
    
    # Dates
    application_date = Column(DateTime(timezone=True), server_default=func.now())
    approval_date = Column(DateTime(timezone=True))
    disbursement_date = Column(DateTime(timezone=True))
    maturity_date = Column(DateTime(timezone=True))
    next_payment_date = Column(DateTime(timezone=True))
    
    # Financial calculations
    total_interest = Column(DECIMAL(12, 2), default=0)
    total_amount = Column(DECIMAL(12, 2), default=0)
    monthly_payment = Column(DECIMAL(10, 2), default=0)
    remaining_balance = Column(DECIMAL(12, 2), default=0)
    amount_paid = Column(DECIMAL(12, 2), default=0)
    
    # Risk and compliance
    credit_score = Column(Integer)
    risk_rating = Column(DECIMAL(3, 2))  # 0.0 to 1.0
    collateral_value = Column(DECIMAL(12, 2))
    
    # Admin fields
    approved_by = Column(String, ForeignKey("users.id"))
    rejection_reason = Column(Text)
    notes = Column(Text)
    
    # Co-lending fields
    lead_lender_percentage = Column(DECIMAL(5, 2), default=100.00)
    co_lenders = Column(JSON)  # Array of co-lender information
    
    # Relationships
    user = relationship("User", back_populates="loans")
    loan_product = relationship("LoanProduct", back_populates="loans")
    repayments = relationship("Repayment", back_populates="loan", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="loan", cascade="all, delete-orphan")
    
    @property
    def is_active_loan(self) -> bool:
        return self.status in [LoanStatus.ACTIVE, LoanStatus.DISBURSED]
    
    @property
    def remaining_term_months(self) -> int:
        """Calculate remaining term in months"""
        if not self.next_payment_date:
            return 0
        return max(0, self.maturity_date.month - self.next_payment_date.month)
    
    @property
    def days_past_due(self) -> int:
        """Calculate days past due"""
        if not self.next_payment_date:
            return 0
        from datetime import datetime
        if self.next_payment_date < datetime.now(self.next_payment_date.tzinfo):
            return (datetime.now(self.next_payment_date.tzinfo) - self.next_payment_date).days
        return 0
    
    def to_dict(self) -> dict:
        """Convert loan to dictionary"""
        return {
            "id": self.id,
            "loan_number": self.loan_number,
            "principal_amount": float(self.principal_amount),
            "interest_rate": float(self.interest_rate),
            "loan_term_months": self.loan_term_months,
            "loan_type": self.loan_type.value,
            "status": self.status.value,
            "application_date": self.application_date,
            "approval_date": self.approval_date,
            "disbursement_date": self.disbursement_date,
            "maturity_date": self.maturity_date,
            "next_payment_date": self.next_payment_date,
            "total_interest": float(self.total_interest),
            "total_amount": float(self.total_amount),
            "monthly_payment": float(self.monthly_payment),
            "remaining_balance": float(self.remaining_balance),
            "amount_paid": float(self.amount_paid),
            "credit_score": self.credit_score,
            "risk_rating": float(self.risk_rating) if self.risk_rating else None,
            "collateral_value": float(self.collateral_value) if self.collateral_value else None,
            "days_past_due": self.days_past_due,
            "remaining_term_months": self.remaining_term_months,
            "loan_product": self.loan_product.name if self.loan_product else None
        }