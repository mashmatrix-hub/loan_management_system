"""
Loan Products API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from typing import List, Optional

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.models.user import User, UserRole
from app.models.loan_product import LoanProduct, LoanProductStatus
from app.schemas import (
    LoanProductCreate, LoanProductResponse, LoanProductUpdate,
    PaginatedResponse, MessageResponse
)
from app.services.loan_product_service import LoanProductService
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/loan-products", tags=["loan-products"])


@router.get("/", response_model=PaginatedResponse)
async def get_loan_products(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    loan_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all loan products (public endpoint for active products)
    """
    try:
        product_service = LoanProductService(db)
        
        # Only show active products to non-admin users
        if not status:
            status = LoanProductStatus.ACTIVE.value
        
        products, total = await product_service.get_loan_products(
            page, per_page, status, loan_type
        )
        
        return {
            "items": products,
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": (total + per_page - 1) // per_page
        }
        
    except Exception as e:
        logger.error(f"Get loan products error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan products"
        )


@router.get("/{product_id}", response_model=LoanProductResponse)
async def get_loan_product_details(
    product_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed loan product information
    """
    try:
        product_service = LoanProductService(db)
        product = await product_service.get_loan_product_by_id(product_id)
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan product not found"
            )
        
        return product
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get loan product details error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan product details"
        )


@router.post("/", response_model=LoanProductResponse, status_code=status.HTTP_201_CREATED)
async def create_loan_product(
    product_data: LoanProductCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new loan product (admin only)
    """
    try:
        product_service = LoanProductService(db)
        product = await product_service.create_loan_product(product_data, current_user.id)
        
        logger.info(f"Loan product created: {product.name} by admin: {current_user.email}")
        
        return product
        
    except ValueError as e:
        logger.warning(f"Loan product creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Loan product creation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create loan product"
        )


@router.put("/{product_id}", response_model=LoanProductResponse)
async def update_loan_product(
    product_id: str,
    product_data: LoanProductUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Update loan product (admin only)
    """
    try:
        product_service = LoanProductService(db)
        product = await product_service.update_loan_product(product_id, product_data, current_user.id)
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan product not found"
            )
        
        logger.info(f"Loan product updated: {product_id} by admin: {current_user.email}")
        
        return product
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update loan product error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update loan product"
        )


@router.delete("/{product_id}", response_model=MessageResponse)
async def delete_loan_product(
    product_id: str,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete loan product (admin only)
    """
    try:
        product_service = LoanProductService(db)
        success = await product_service.delete_loan_product(product_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan product not found"
            )
        
        logger.info(f"Loan product deleted: {product_id} by admin: {current_user.email}")
        
        return {"message": "Loan product deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete loan product error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete loan product"
        )


@router.post("/{product_id}/activate", response_model=MessageResponse)
async def activate_loan_product(
    product_id: str,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Activate loan product (admin only)
    """
    try:
        product_service = LoanProductService(db)
        success = await product_service.update_product_status(product_id, LoanProductStatus.ACTIVE.value)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan product not found"
            )
        
        logger.info(f"Loan product activated: {product_id} by admin: {current_user.email}")
        
        return {"message": "Loan product activated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Activate loan product error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate loan product"
        )


@router.post("/{product_id}/deactivate", response_model=MessageResponse)
async def deactivate_loan_product(
    product_id: str,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Deactivate loan product (admin only)
    """
    try:
        product_service = LoanProductService(db)
        success = await product_service.update_product_status(product_id, LoanProductStatus.INACTIVE.value)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan product not found"
            )
        
        logger.info(f"Loan product deactivated: {product_id} by admin: {current_user.email}")
        
        return {"message": "Loan product deactivated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Deactivate loan product error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate loan product"
        )


@router.get("/{product_id}/eligibility-check")
async def check_loan_product_eligibility(
    product_id: str,
    credit_score: int = Query(..., ge=300, le=850),
    annual_income: Optional[float] = Query(None),
    business_age_months: Optional[int] = Query(None),
    requested_amount: Optional[float] = Query(None),
    loan_term_months: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Check eligibility for a loan product
    """
    try:
        product_service = LoanProductService(db)
        eligibility = await product_service.check_product_eligibility(
            product_id, credit_score, annual_income, 
            business_age_months, requested_amount, loan_term_months
        )
        
        if eligibility is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan product not found"
            )
        
        return eligibility
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Check eligibility error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check eligibility"
        )


@router.get("/{product_id}/calculate-payment")
async def calculate_monthly_payment(
    product_id: str,
    principal_amount: float = Query(..., gt=0),
    loan_term_months: int = Query(..., gt=0),
    interest_rate: Optional[float] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Calculate monthly payment for loan product
    """
    try:
        product_service = LoanProductService(db)
        calculation = await product_service.calculate_monthly_payment(
            product_id, principal_amount, loan_term_months, interest_rate
        )
        
        if calculation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan product not found"
            )
        
        return calculation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Calculate payment error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate payment"
        )