"""
Database models for the Loan Management System
"""

from sqlalchemy import Column, String, Boolean, DateTime, Integer, Float, Text, Enum, ForeignKey, JSON, DECIMAL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


class UserRole(PyEnum):
    """User role enumeration"""
    ADMIN = "admin"
    BUSINESS = "business"
    INDIVIDUAL = "individual"


class User(Base):
    """User model for authentication and profile"""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone = Column(String)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.INDIVIDUAL)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # Business specific fields
    company_name = Column(String)
    business_type = Column(String)
    registration_number = Column(String)
    tax_id = Column(String)
    
    # Profile fields
    address = Column(Text)
    city = Column(String)
    state = Column(String)
    zip_code = Column(String)
    country = Column(String, default="US")
    date_of_birth = Column(DateTime(timezone=True))
    
    # Relationships
    loans = relationship("Loan", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_business(self) -> bool:
        return self.role == UserRole.BUSINESS
    
    @property
    def is_individual(self) -> bool:
        return self.role == UserRole.INDIVIDUAL
    
    def to_dict(self) -> dict:
        """Convert user to dictionary (excluding sensitive data)"""
        return {
            "id": self.id,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "phone": self.phone,
            "role": self.role.value,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at,
            "company_name": self.company_name,
            "business_type": self.business_type,
            "registration_number": self.registration_number,
            "address": self.address,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            "country": self.country
        }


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


class LoanProductStatus(PyEnum):
    """Loan product status enumeration"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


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


class DocumentType(PyEnum):
    """Document type enumeration"""
    IDENTITY = "identity"
    INCOME_PROOF = "income_proof"
    BUSINESS_LICENSE = "business_license"
    FINANCIAL_STATEMENT = "financial_statement"
    COLLATERAL_DOCUMENT = "collateral_document"
    INSURANCE = "insurance"
    TAX_RETURN = "tax_return"
    BANK_STATEMENT = "bank_statement"
    OTHER = "other"


class Document(Base):
    """Document management model"""
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=True)  # Optional for loan-specific docs
    loan_id = Column(String, ForeignKey("loans.id"), nullable=True)
    
    # Document details
    name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String)
    document_type = Column(Enum(DocumentType), nullable=False)
    
    # Metadata
    description = Column(Text)
    tags = Column(JSON)  # Array of tags
    is_verified = Column(Boolean, default=False)
    verified_by = Column(String, ForeignKey("users.id"))
    verified_at = Column(DateTime(timezone=True))
    verification_notes = Column(Text)
    
    # Versioning
    version = Column(Integer, default=1)
    parent_document_id = Column(String, ForeignKey("documents.id"))
    
    # Dates
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="documents")
    loan = relationship("Loan", back_populates="documents")
    verified_by_user = relationship("User", foreign_keys=[verified_by])
    parent_document = relationship("Document", remote_side=[id])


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


class SystemSetting(Base):
    """System configuration settings"""
    __tablename__ = "system_settings"
    
    key = Column(String, primary_key=True)
    value = Column(JSON)
    description = Column(Text)
    data_type = Column(String, default="string")  # string, number, boolean, json
    is_encrypted = Column(Boolean, default=False)
    updated_by = Column(String, ForeignKey("users.id"))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    updated_by_user = relationship("User", foreign_keys=[updated_by])