"""
Loan product model
"""

from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, Text, Enum, ForeignKey, DECIMAL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class LoanProductStatus(PyEnum):
    """Loan product status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class LoanType(PyEnum):
    """Loan type enumeration"""
    BUSINESS = "business"
    EQUIPMENT = "equipment"
    REAL_ESTATE = "real_estate"
    WORKING_CAPITAL = "working_capital"
    STARTUP = "startup"
    BRIDGE = "bridge"


class LoanProduct(Base):
    """Loan product configuration model"""
    __tablename__ = "loan_products"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text)
    loan_type = Column(Enum(LoanType), nullable=False)
    
    # Loan terms
    min_amount = Column(DECIMAL(12, 2), nullable=False)
    max_amount = Column(DECIMAL(12, 2), nullable=False)
    min_term_months = Column(Integer, nullable=False)
    max_term_months = Column(Integer, nullable=False)
    
    # Interest and fees
    base_interest_rate = Column(DECIMAL(5, 4), nullable=False)
    processing_fee_percentage = Column(DECIMAL(5, 4), default=0)
    processing_fee_flat = Column(DECIMAL(8, 2), default=0)
    
    # Eligibility criteria
    min_credit_score = Column(Integer, default=600)
    max_debt_to_income_ratio = Column(DECIMAL(5, 4))
    min_business_age_months = Column(Integer, default=12)
    min_annual_revenue = Column(DECIMAL(12, 2))
    
    # Collateral requirements
    requires_collateral = Column(Boolean, default=False)
    min_collateral_coverage = Column(DECIMAL(5, 4))  # e.g., 0.8 for 80% coverage
    
    # Features
    allows_prepayment = Column(Boolean, default=True)
    prepayment_penalty = Column(DECIMAL(5, 4), default=0)
    supports_co_lending = Column(Boolean, default=False)
    
    # Status and metadata
    status = Column(Enum(LoanProductStatus), default=LoanProductStatus.ACTIVE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(String, ForeignKey("users.id"))
    
    # Relationships
    loans = relationship("Loan", back_populates="loan_product", cascade="all, delete-orphan")
    
    def to_dict(self) -> dict:
        """Convert loan product to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "loan_type": self.loan_type.value,
            "min_amount": float(self.min_amount),
            "max_amount": float(self.max_amount),
            "min_term_months": self.min_term_months,
            "max_term_months": self.max_term_months,
            "base_interest_rate": float(self.base_interest_rate),
            "processing_fee_percentage": float(self.processing_fee_percentage),
            "processing_fee_flat": float(self.processing_fee_flat),
            "min_credit_score": self.min_credit_score,
            "max_debt_to_income_ratio": float(self.max_debt_to_income_ratio) if self.max_debt_to_income_ratio else None,
            "min_business_age_months": self.min_business_age_months,
            "min_annual_revenue": float(self.min_annual_revenue) if self.min_annual_revenue else None,
            "requires_collateral": self.requires_collateral,
            "min_collateral_coverage": float(self.min_collateral_coverage) if self.min_collateral_coverage else None,
            "allows_prepayment": self.allows_prepayment,
            "prepayment_penalty": float(self.prepayment_penalty),
            "supports_co_lending": self.supports_co_lending,
            "status": self.status.value,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }