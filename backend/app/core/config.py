"""
Configuration settings for the Loan Management System
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import secrets


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Enterprise Loan Management System"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/loan_management"
    
    # CORS
    ALLOWED_HOSTS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8080"
    ]
    
    # Redis (for caching and sessions)
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_TTL: int = 3600  # 1 hour
    
    # Email Configuration
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 587
    EMAIL_USERNAME: str = ""
    EMAIL_PASSWORD: str = ""
    EMAIL_FROM_NAME: str = "Loan Management System"
    EMAIL_FROM_EMAIL: str = "noreply@loanmanagementsystem.com"
    
    # File Upload
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_FILE_TYPES: List[str] = [
        "pdf", "doc", "docx", "xls", "xlsx", 
        "jpg", "jpeg", "png", "txt", "csv"
    ]
    UPLOAD_DIR: str = "uploads"
    
    # Business Logic
    DEFAULT_INTEREST_RATE: float = 5.5
    MIN_LOAN_AMOUNT: float = 1000.0
    MAX_LOAN_AMOUNT: float = 1000000.0
    DEFAULT_CREDIT_SCORE: int = 650
    MAX_LOAN_TERM_MONTHS: int = 60
    
    # Risk Management
    HIGH_RISK_THRESHOLD: float = 0.7
    MEDIUM_RISK_THRESHOLD: float = 0.4
    AUTO_APPROVE_THRESHOLD: float = 0.8
    
    # Billing
    LATE_FEE_PERCENTAGE: float = 0.05
    LATE_FEE_FLAT: float = 25.0
    PROCESSING_FEE_PERCENTAGE: float = 0.02
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Celery (for background tasks)
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    
    # Compliance
    AUDIT_LOG_RETENTION_DAYS: int = 2555  # 7 years
    DATA_RETENTION_DAYS: int = 2555  # 7 years
    
    # External APIs (for credit scoring, etc.)
    CREDIT_BUREAU_API_URL: str = ""
    CREDIT_BUREAU_API_KEY: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()


# Validation functions
def validate_settings():
    """Validate critical settings"""
    errors = []
    
    if not settings.SECRET_KEY or len(settings.SECRET_KEY) < 32:
        errors.append("SECRET_KEY must be at least 32 characters long")
    
    if not settings.DATABASE_URL.startswith("postgresql://"):
        errors.append("DATABASE_URL must be a PostgreSQL connection string")
    
    if not settings.ALLOWED_HOSTS:
        errors.append("ALLOWED_HOSTS must not be empty")
    
    if len(errors) > 0:
        raise ValueError("Configuration errors:\n" + "\n".join(errors))
    
    return True


# Validate settings on import
try:
    validate_settings()
except ValueError as e:
    print(f"⚠️ Configuration Warning: {e}")