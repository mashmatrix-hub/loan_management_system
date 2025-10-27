"""
Main API router that combines all route modules
"""

from fastapi import APIRouter

from app.api import auth, loans, loan_products

# Create main API router
api_router = APIRouter()

# Include route modules
api_router.include_router(auth.router, prefix="/auth")
api_router.include_router(loans.router)
api_router.include_router(loan_products.router)

# Additional route modules can be added here as they're created:
# api_router.include_router(repayments.router, prefix="/repayments")
# api_router.include_router(documents.router, prefix="/documents")
# api_router.include_router(notifications.router, prefix="/notifications")
# api_router.include_router(admin.router, prefix="/admin")