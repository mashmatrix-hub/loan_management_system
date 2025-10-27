"""
Pydantic schemas for request/response validation
"""

from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    phone: Optional[str] = None
    company_name: Optional[str] = None
    business_type: Optional[str] = None
    registration_number: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = "US"
    date_of_birth: Optional[datetime] = None


class UserCreate(UserBase):
    password: str
    role: str = "individual"


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    company_name: Optional[str] = None
    business_type: Optional[str] = None
    registration_number: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    date_of_birth: Optional[datetime] = None


class UserResponse(UserBase):
    id: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    company_name: Optional[str] = None
    business_type: Optional[str] = None
    registration_number: Optional[str] = None
    tax_id: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    
    class Config:
        from_attributes = True


# Authentication Schemas
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefresh(BaseModel):
    refresh_token: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


# Loan Product Schemas
class LoanProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    loan_type: str
    min_amount: float
    max_amount: float
    min_term_months: int
    max_term_months: int
    base_interest_rate: float
    processing_fee_percentage: Optional[float] = 0
    processing_fee_flat: Optional[float] = 0
    min_credit_score: Optional[int] = 600
    max_debt_to_income_ratio: Optional[float] = None
    min_business_age_months: Optional[int] = 12
    min_annual_revenue: Optional[float] = None
    requires_collateral: bool = False
    min_collateral_coverage: Optional[float] = None
    allows_prepayment: bool = True
    prepayment_penalty: Optional[float] = 0
    supports_co_lending: bool = False


class LoanProductCreate(LoanProductBase):
    pass


class LoanProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    loan_type: Optional[str] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
    min_term_months: Optional[int] = None
    max_term_months: Optional[int] = None
    base_interest_rate: Optional[float] = None
    processing_fee_percentage: Optional[float] = None
    processing_fee_flat: Optional[float] = None
    min_credit_score: Optional[int] = None
    max_debt_to_income_ratio: Optional[float] = None
    min_business_age_months: Optional[int] = None
    min_annual_revenue: Optional[float] = None
    requires_collateral: Optional[bool] = None
    min_collateral_coverage: Optional[float] = None
    allows_prepayment: Optional[bool] = None
    prepayment_penalty: Optional[float] = None
    supports_co_lending: Optional[bool] = None
    status: Optional[str] = None


class LoanProductResponse(LoanProductBase):
    id: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Loan Schemas
class LoanBase(BaseModel):
    loan_product_id: str
    principal_amount: float
    loan_term_months: int
    loan_type: str
    credit_score: Optional[int] = None
    collateral_value: Optional[float] = None
    notes: Optional[str] = None


class LoanCreate(LoanBase):
    @validator('principal_amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Principal amount must be positive')
        return v


class LoanUpdate(BaseModel):
    principal_amount: Optional[float] = None
    loan_term_months: Optional[int] = None
    loan_type: Optional[str] = None
    interest_rate: Optional[float] = None
    credit_score: Optional[int] = None
    collateral_value: Optional[float] = None
    notes: Optional[str] = None


class LoanApplicationDecision(BaseModel):
    decision: str  # "approve" or "reject"
    interest_rate: Optional[float] = None
    approved_amount: Optional[float] = None
    rejection_reason: Optional[str] = None
    notes: Optional[str] = None


class LoanResponse(LoanBase):
    id: str
    loan_number: str
    status: str
    application_date: datetime
    approval_date: Optional[datetime] = None
    disbursement_date: Optional[datetime] = None
    maturity_date: Optional[datetime] = None
    next_payment_date: Optional[datetime] = None
    total_interest: float
    total_amount: float
    monthly_payment: float
    remaining_balance: float
    amount_paid: float
    interest_rate: float
    credit_score: Optional[int] = None
    risk_rating: Optional[float] = None
    collateral_value: Optional[float] = None
    rejection_reason: Optional[str] = None
    notes: Optional[str] = None
    days_past_due: int
    remaining_term_months: int
    loan_product: Optional[str] = None
    
    class Config:
        from_attributes = True


# Repayment Schemas
class RepaymentBase(BaseModel):
    paid_amount: float
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None
    notes: Optional[str] = None


class RepaymentCreate(RepaymentBase):
    pass


class RepaymentResponse(RepaymentBase):
    id: str
    payment_number: int
    due_date: datetime
    due_amount: float
    principal_amount: float
    interest_amount: float
    fees_amount: float
    status: str
    paid_date: Optional[datetime] = None
    late_fee: float
    late_fee_paid: float
    is_overdue: bool
    days_late: int
    remaining_amount: float
    
    class Config:
        from_attributes = True


# Document Schemas
class DocumentBase(BaseModel):
    name: str
    document_type: str
    description: Optional[str] = None
    tags: Optional[List[str]] = None


class DocumentResponse(DocumentBase):
    id: str
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    is_verified: bool
    verified_by: Optional[str] = None
    verified_at: Optional[datetime] = None
    verification_notes: Optional[str] = None
    version: int
    uploaded_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class DocumentVerification(BaseModel):
    is_verified: bool
    verification_notes: Optional[str] = None


# Notification Schemas
class NotificationResponse(BaseModel):
    id: str
    title: str
    message: str
    notification_type: str
    is_read: bool
    read_at: Optional[datetime] = None
    is_sent: bool
    sent_at: Optional[datetime] = None
    related_entity_type: Optional[str] = None
    related_entity_id: Optional[str] = None
    action_url: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Common Schemas
class PaginatedResponse(BaseModel):
    items: List
    total: int
    page: int
    per_page: int
    pages: int


class MessageResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None


# Dashboard Schemas
class DashboardStats(BaseModel):
    total_loans: int
    active_loans: int
    total_amount_disbursed: float
    total_amount_outstanding: float
    total_collections: float
    overdue_loans: int
    default_rate: float
    average_interest_rate: float


class LoanAnalytics(BaseModel):
    total_applications: int
    pending_applications: int
    approved_applications: int
    rejected_applications: int
    disbursed_loans: int
    monthly_disbursements: List[dict]
    loan_type_distribution: List[dict]
    risk_distribution: List[dict]


# Audit Log Schemas
class AuditLogResponse(BaseModel):
    id: str
    action: str
    entity_type: str
    entity_id: Optional[str] = None
    old_values: Optional[dict] = None
    new_values: Optional[dict] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True