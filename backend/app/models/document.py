"""
Document model for file management
"""

from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text, Enum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum

from app.core.database import Base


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