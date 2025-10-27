"""
Loan Management API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete, func, and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
import uuid
import os

from app.core.database import get_db
from app.core.security import get_current_user, require_admin, require_client
from app.models.user import User, UserRole
from app.models.loan import Loan, LoanStatus, LoanType
from app.models.loan_product import LoanProduct
from app.schemas import (
    LoanCreate, LoanResponse, LoanUpdate, LoanApplicationDecision,
    PaginatedResponse, MessageResponse, ErrorResponse,
    DashboardStats, LoanAnalytics
)
from app.services.loan_service import LoanService
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter(prefix="/loans", tags=["loans"])


@router.post("/", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
async def create_loan_application(
    loan_data: LoanCreate,
    current_user: User = Depends(require_client),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new loan application
    """
    try:
        loan_service = LoanService(db)
        loan = await loan_service.create_loan_application(current_user.id, loan_data)
        
        logger.info(f"Loan application created: {loan.loan_number} for user: {current_user.email}")
        
        return loan
        
    except ValueError as e:
        logger.warning(f"Loan application creation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Loan application creation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create loan application"
        )


@router.get("/", response_model=PaginatedResponse)
async def get_loans(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    loan_type: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get loans based on user role
    - Clients: Get their own loans
    - Admins: Get all loans
    """
    try:
        loan_service = LoanService(db)
        
        if current_user.role == UserRole.ADMIN:
            # Admin can see all loans with filtering
            loans, total = await loan_service.get_all_loans(page, per_page, status, loan_type)
        else:
            # Clients can see only their loans
            loans, total = await loan_service.get_user_loans(current_user.id, page, per_page, status, loan_type)
        
        return {
            "items": loans,
            "total": total,
            "page": page,
            "per_page": per_page,
            "pages": (total + per_page - 1) // per_page
        }
        
    except Exception as e:
        logger.error(f"Get loans error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loans"
        )


@router.get("/{loan_id}", response_model=LoanResponse)
async def get_loan_details(
    loan_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed loan information
    """
    try:
        loan_service = LoanService(db)
        loan = await loan_service.get_loan_details(loan_id, current_user.id, current_user.role)
        
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        return loan
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get loan details error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan details"
        )


@router.put("/{loan_id}", response_model=LoanResponse)
async def update_loan(
    loan_id: str,
    loan_data: LoanUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update loan information
    - Clients: Can only update draft loans
    - Admins: Can update any loan
    """
    try:
        loan_service = LoanService(db)
        
        if current_user.role == UserRole.ADMIN:
            loan = await loan_service.update_loan_admin(loan_id, loan_data)
        else:
            loan = await loan_service.update_loan_client(loan_id, current_user.id, loan_data)
        
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        logger.info(f"Loan updated: {loan_id} by user: {current_user.email}")
        
        return loan
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update loan error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update loan"
        )


@router.delete("/{loan_id}", response_model=MessageResponse)
async def delete_loan(
    loan_id: str,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a loan (admin only)
    """
    try:
        loan_service = LoanService(db)
        success = await loan_service.delete_loan(loan_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        logger.info(f"Loan deleted: {loan_id} by admin: {current_user.email}")
        
        return {"message": "Loan deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete loan error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete loan"
        )


@router.post("/{loan_id}/submit", response_model=MessageResponse)
async def submit_loan_application(
    loan_id: str,
    current_user: User = Depends(require_client),
    db: AsyncSession = Depends(get_db)
):
    """
    Submit loan application for review
    """
    try:
        loan_service = LoanService(db)
        success = await loan_service.submit_loan_application(loan_id, current_user.id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found or cannot be submitted"
            )
        
        logger.info(f"Loan application submitted: {loan_id} by user: {current_user.email}")
        
        return {"message": "Loan application submitted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Submit loan application error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit loan application"
        )


@router.post("/{loan_id}/approve", response_model=LoanResponse)
async def approve_loan_application(
    loan_id: str,
    decision: LoanApplicationDecision,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Approve or reject loan application (admin only)
    """
    try:
        if decision.decision not in ["approve", "reject"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Decision must be 'approve' or 'reject'"
            )
        
        loan_service = LoanService(db)
        
        if decision.decision == "approve":
            loan = await loan_service.approve_loan(
                loan_id, 
                decision.interest_rate, 
                decision.approved_amount,
                current_user.id,
                decision.notes
            )
        else:
            loan = await loan_service.reject_loan(
                loan_id, 
                decision.rejection_reason,
                current_user.id,
                decision.notes
            )
        
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        logger.info(f"Loan {decision.decision}d: {loan_id} by admin: {current_user.email}")
        
        return loan
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Loan decision error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process loan decision"
        )


@router.post("/{loan_id}/disburse", response_model=LoanResponse)
async def disburse_loan(
    loan_id: str,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Disburse approved loan (admin only)
    """
    try:
        loan_service = LoanService(db)
        loan = await loan_service.disburse_loan(loan_id, current_user.id)
        
        if not loan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found or cannot be disbursed"
            )
        
        logger.info(f"Loan disbursed: {loan_id} by admin: {current_user.email}")
        
        return loan
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Loan disbursement error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to disburse loan"
        )


@router.get("/{loan_id}/repayments", response_model=List)
async def get_loan_repayments(
    loan_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get loan repayment schedule
    """
    try:
        loan_service = LoanService(db)
        repayments = await loan_service.get_loan_repayments(loan_id, current_user.id, current_user.role)
        
        if repayments is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Loan not found"
            )
        
        return repayments
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get loan repayments error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan repayments"
        )


@router.get("/dashboard/stats", response_model=DashboardStats)
async def get_loan_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get dashboard statistics
    - Clients: Get their loan stats
    - Admins: Get system-wide stats
    """
    try:
        loan_service = LoanService(db)
        
        if current_user.role == UserRole.ADMIN:
            stats = await loan_service.get_admin_dashboard_stats()
        else:
            stats = await loan_service.get_client_dashboard_stats(current_user.id)
        
        return stats
        
    except Exception as e:
        logger.error(f"Get dashboard stats error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard statistics"
        )


@router.get("/dashboard/analytics", response_model=LoanAnalytics)
async def get_loan_analytics(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed loan analytics (admin only)
    """
    try:
        loan_service = LoanService(db)
        analytics = await loan_service.get_loan_analytics()
        
        return analytics
        
    except Exception as e:
        logger.error(f"Get loan analytics error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch loan analytics"
        )


@router.get("/reports/export")
async def export_loans_report(
    format: str = Query("csv", regex="^(csv|xlsx)$"),
    status: Optional[str] = Query(None),
    loan_type: Optional[str] = Query(None),
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db)
):
    """
    Export loans report (admin only)
    """
    try:
        loan_service = LoanService(db)
        file_path = await loan_service.export_loans_report(format, status, loan_type)
        
        if not file_path:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate report"
            )
        
        filename = f"loans_report.{format}"
        
        logger.info(f"Loans report exported: {filename} by admin: {current_user.email}")
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type='application/octet-stream'
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export loans report error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to export loans report"
        )