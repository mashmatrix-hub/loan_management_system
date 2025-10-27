"""
Loan service for business logic
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete, func, and_, or_
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timedelta
import math

from app.models.user import User, UserRole
from app.models.loan import Loan, LoanStatus, LoanType
from app.models.loan_product import LoanProduct
from app.models.repayment import Repayment, PaymentStatus
from app.schemas import (
    LoanCreate, LoanUpdate, LoanResponse, LoanApplicationDecision,
    DashboardStats, LoanAnalytics
)
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class LoanService:
    """Service for loan-related operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_loan_application(self, user_id: str, loan_data: LoanCreate) -> LoanResponse:
        """Create a new loan application"""
        # Validate loan product
        result = await self.db.execute(
            select(LoanProduct).where(
                and_(
                    LoanProduct.id == loan_data.loan_product_id,
                    LoanProduct.status == "active"
                )
            )
        )
        loan_product = result.scalar_one_or_none()
        
        if not loan_product:
            raise ValueError("Invalid loan product")
        
        # Validate amount and term
        if loan_data.principal_amount < float(loan_product.min_amount):
            raise ValueError(f"Minimum loan amount is ${loan_product.min_amount:,.2f}")
        
        if loan_data.principal_amount > float(loan_product.max_amount):
            raise ValueError(f"Maximum loan amount is ${loan_product.max_amount:,.2f}")
        
        if loan_data.loan_term_months < loan_product.min_term_months:
            raise ValueError(f"Minimum term is {loan_product.min_term_months} months")
        
        if loan_data.loan_term_months > loan_product.max_term_months:
            raise ValueError(f"Maximum term is {loan_product.max_term_months} months")
        
        # Generate loan number
        loan_number = await self._generate_loan_number()
        
        # Create loan
        loan = Loan(
            user_id=user_id,
            loan_product_id=loan_data.loan_product_id,
            loan_number=loan_number,
            principal_amount=loan_data.principal_amount,
            interest_rate=loan_product.base_interest_rate,
            loan_term_months=loan_data.loan_term_months,
            loan_type=LoanType(loan_data.loan_type),
            status=LoanStatus.DRAFT,
            credit_score=loan_data.credit_score,
            collateral_value=loan_data.collateral_value,
            notes=loan_data.notes
        )
        
        # Calculate loan details
        await self._calculate_loan_details(loan)
        
        self.db.add(loan)
        await self.db.commit()
        await self.db.refresh(loan)
        
        return loan
    
    async def get_user_loans(self, user_id: str, page: int = 1, per_page: int = 20, 
                           status: Optional[str] = None, loan_type: Optional[str] = None) -> Tuple[List[LoanResponse], int]:
        """Get loans for a specific user"""
        query = select(Loan).where(Loan.user_id == user_id)
        
        # Apply filters
        if status:
            query = query.where(Loan.status == status)
        
        if loan_type:
            query = query.where(Loan.loan_type == loan_type)
        
        # Get total count
        count_result = await self.db.execute(select(func.count(Loan.id)).select_from(query.subquery()))
        total = count_result.scalar()
        
        # Get paginated results
        query = query.order_by(Loan.application_date.desc())
        query = query.offset((page - 1) * per_page).limit(per_page)
        
        result = await self.db.execute(query)
        loans = result.scalars().all()
        
        return loans, total
    
    async def get_all_loans(self, page: int = 1, per_page: int = 20,
                          status: Optional[str] = None, loan_type: Optional[str] = None) -> Tuple[List[LoanResponse], int]:
        """Get all loans (admin only)"""
        query = select(Loan).join(User)  # Include user information
        
        # Apply filters
        if status:
            query = query.where(Loan.status == status)
        
        if loan_type:
            query = query.where(Loan.loan_type == loan_type)
        
        # Get total count
        count_result = await self.db.execute(select(func.count(Loan.id)).select_from(query.subquery()))
        total = count_result.scalar()
        
        # Get paginated results
        query = query.order_by(Loan.application_date.desc())
        query = query.offset((page - 1) * per_page).limit(per_page)
        
        result = await self.db.execute(query)
        loans = result.scalars().all()
        
        return loans, total
    
    async def get_loan_details(self, loan_id: str, user_id: str, user_role: UserRole) -> Optional[LoanResponse]:
        """Get detailed loan information"""
        if user_role == UserRole.ADMIN:
            # Admin can see all loans
            result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        else:
            # Users can only see their own loans
            result = await self.db.execute(
                select(Loan).where(and_(Loan.id == loan_id, Loan.user_id == user_id))
            )
        
        loan = result.scalar_one_or_none()
        return loan
    
    async def update_loan_client(self, loan_id: str, user_id: str, loan_data: LoanUpdate) -> Optional[LoanResponse]:
        """Update loan by client (only draft loans)"""
        result = await self.db.execute(
            select(Loan).where(and_(Loan.id == loan_id, Loan.user_id == user_id))
        )
        loan = result.scalar_one_or_none()
        
        if not loan:
            return None
        
        # Clients can only update draft loans
        if loan.status != LoanStatus.DRAFT:
            raise ValueError("Only draft loans can be updated")
        
        # Update allowed fields
        update_data = {}
        for field, value in loan_data.dict(exclude_unset=True).items():
            if hasattr(Loan, field):
                update_data[field] = value
        
        if update_data:
            await self.db.execute(
                update(Loan).where(Loan.id == loan_id).values(**update_data)
            )
            await self.db.commit()
        
        # Get updated loan
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        return result.scalar_one_or_none()
    
    async def update_loan_admin(self, loan_id: str, loan_data: LoanUpdate) -> Optional[LoanResponse]:
        """Update loan by admin (any loan)"""
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        loan = result.scalar_one_or_none()
        
        if not loan:
            return None
        
        # Update fields
        update_data = {}
        for field, value in loan_data.dict(exclude_unset=True).items():
            if hasattr(Loan, field):
                update_data[field] = value
        
        if update_data:
            await self.db.execute(
                update(Loan).where(Loan.id == loan_id).values(**update_data)
            )
            await self.db.commit()
        
        # Get updated loan
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        return result.scalar_one_or_none()
    
    async def delete_loan(self, loan_id: str) -> bool:
        """Delete a loan"""
        result = await self.db.execute(delete(Loan).where(Loan.id == loan_id))
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def submit_loan_application(self, loan_id: str, user_id: str) -> bool:
        """Submit loan application for review"""
        result = await self.db.execute(
            select(Loan).where(and_(Loan.id == loan_id, Loan.user_id == user_id))
        )
        loan = result.scalar_one_or_none()
        
        if not loan or loan.status != LoanStatus.DRAFT:
            return False
        
        # Update status
        await self.db.execute(
            update(Loan)
            .where(Loan.id == loan_id)
            .values(status=LoanStatus.PENDING)
        )
        await self.db.commit()
        
        return True
    
    async def approve_loan(self, loan_id: str, interest_rate: Optional[float], 
                          approved_amount: Optional[float], admin_id: str, notes: Optional[str] = None) -> Optional[LoanResponse]:
        """Approve a loan application"""
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        loan = result.scalar_one_or_none()
        
        if not loan or loan.status not in [LoanStatus.PENDING, LoanStatus.UNDER_REVIEW]:
            return None
        
        # Update loan with approval details
        update_data = {
            "status": LoanStatus.APPROVED,
            "approval_date": datetime.utcnow(),
            "approved_by": admin_id,
            "notes": notes
        }
        
        if interest_rate:
            update_data["interest_rate"] = interest_rate
        
        if approved_amount:
            update_data["principal_amount"] = approved_amount
        
        await self.db.execute(update(Loan).where(Loan.id == loan_id).values(**update_data))
        
        # Refresh loan and recalculate details
        loan = (await self.db.execute(select(Loan).where(Loan.id == loan_id))).scalar_one_or_none()
        await self._calculate_loan_details(loan)
        
        await self.db.commit()
        
        return loan
    
    async def reject_loan(self, loan_id: str, rejection_reason: str, admin_id: str, notes: Optional[str] = None) -> Optional[LoanResponse]:
        """Reject a loan application"""
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        loan = result.scalar_one_or_none()
        
        if not loan or loan.status not in [LoanStatus.PENDING, LoanStatus.UNDER_REVIEW]:
            return None
        
        # Update loan
        update_data = {
            "status": LoanStatus.REJECTED,
            "approval_date": datetime.utcnow(),
            "approved_by": admin_id,
            "rejection_reason": rejection_reason,
            "notes": notes
        }
        
        await self.db.execute(update(Loan).where(Loan.id == loan_id).values(**update_data))
        await self.db.commit()
        
        # Get updated loan
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        return result.scalar_one_or_none()
    
    async def disburse_loan(self, loan_id: str, admin_id: str) -> Optional[LoanResponse]:
        """Disburse an approved loan"""
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        loan = result.scalar_one_or_none()
        
        if not loan or loan.status != LoanStatus.APPROVED:
            return None
        
        # Update loan
        disbursement_date = datetime.utcnow()
        maturity_date = disbursement_date + timedelta(days=loan.loan_term_months * 30)
        
        # Calculate first payment date (30 days from disbursement)
        next_payment_date = disbursement_date + timedelta(days=30)
        
        await self.db.execute(
            update(Loan)
            .where(Loan.id == loan_id)
            .values(
                status=LoanStatus.DISBURSED,
                disbursement_date=disbursement_date,
                maturity_date=maturity_date,
                next_payment_date=next_payment_date,
                remaining_balance=loan.principal_amount
            )
        )
        
        # Create repayment schedule
        await self._create_repayment_schedule(loan_id, loan.principal_amount, 
                                            float(loan.interest_rate), loan.loan_term_months)
        
        await self.db.commit()
        
        # Get updated loan
        result = await self.db.execute(select(Loan).where(Loan.id == loan_id))
        return result.scalar_one_or_none()
    
    async def get_loan_repayments(self, loan_id: str, user_id: str, user_role: UserRole) -> Optional[List]:
        """Get loan repayment schedule"""
        # Check loan access
        loan = await self.get_loan_details(loan_id, user_id, user_role)
        
        if not loan:
            return None
        
        # Get repayments
        result = await self.db.execute(
            select(Repayment).where(Repayment.loan_id == loan_id).order_by(Repayment.payment_number)
        )
        repayments = result.scalars().all()
        
        return repayments
    
    async def get_client_dashboard_stats(self, user_id: str) -> DashboardStats:
        """Get dashboard statistics for a client"""
        # Get user's loans
        result = await self.db.execute(
            select(Loan).where(Loan.user_id == user_id)
        )
        loans = result.scalars().all()
        
        # Calculate statistics
        total_loans = len(loans)
        active_loans = sum(1 for loan in loans if loan.is_active_loan)
        total_amount_disbursed = sum(float(loan.principal_amount) for loan in loans if loan.status == LoanStatus.DISBURSED)
        total_amount_outstanding = sum(float(loan.remaining_balance) for loan in loans if loan.is_active_loan)
        total_collections = sum(float(loan.amount_paid) for loan in loans)
        overdue_loans = sum(1 for loan in loans if loan.days_past_due > 0)
        
        # Calculate rates
        default_rate = (overdue_loans / active_loans * 100) if active_loans > 0 else 0
        avg_interest_rate = sum(float(loan.interest_rate) for loan in loans) / len(loans) if loans else 0
        
        return DashboardStats(
            total_loans=total_loans,
            active_loans=active_loans,
            total_amount_disbursed=total_amount_disbursed,
            total_amount_outstanding=total_amount_outstanding,
            total_collections=total_collections,
            overdue_loans=overdue_loans,
            default_rate=round(default_rate, 2),
            average_interest_rate=round(avg_interest_rate, 4)
        )
    
    async def get_admin_dashboard_stats(self) -> DashboardStats:
        """Get dashboard statistics for admin"""
        # Get all loans
        result = await self.db.execute(select(Loan))
        loans = result.scalars().all()
        
        # Calculate statistics
        total_loans = len(loans)
        active_loans = sum(1 for loan in loans if loan.is_active_loan)
        total_amount_disbursed = sum(float(loan.principal_amount) for loan in loans if loan.status == LoanStatus.DISBURSED)
        total_amount_outstanding = sum(float(loan.remaining_balance) for loan in loans if loan.is_active_loan)
        total_collections = sum(float(loan.amount_paid) for loan in loans)
        overdue_loans = sum(1 for loan in loans if loan.days_past_due > 0)
        
        # Calculate rates
        default_rate = (overdue_loans / active_loans * 100) if active_loans > 0 else 0
        avg_interest_rate = sum(float(loan.interest_rate) for loan in loans) / len(loans) if loans else 0
        
        return DashboardStats(
            total_loans=total_loans,
            active_loans=active_loans,
            total_amount_disbursed=total_amount_disbursed,
            total_amount_outstanding=total_amount_outstanding,
            total_collections=total_collections,
            overdue_loans=overdue_loans,
            default_rate=round(default_rate, 2),
            average_interest_rate=round(avg_interest_rate, 4)
        )
    
    async def get_loan_analytics(self) -> LoanAnalytics:
        """Get detailed loan analytics"""
        # Get all loans with joins
        result = await self.db.execute(select(Loan))
        loans = result.scalars().all()
        
        # Basic counts
        total_applications = len(loans)
        pending_applications = sum(1 for loan in loans if loan.status == LoanStatus.PENDING)
        approved_applications = sum(1 for loan in loans if loan.status == LoanStatus.APPROVED)
        rejected_applications = sum(1 for loan in loans if loan.status == LoanStatus.REJECTED)
        disbursed_loans = sum(1 for loan in loans if loan.status == LoanStatus.DISBURSED)
        
        # Monthly disbursements (last 12 months)
        monthly_disbursements = await self._get_monthly_disbursements()
        
        # Loan type distribution
        loan_type_distribution = []
        for loan_type in LoanType:
            count = sum(1 for loan in loans if loan.loan_type == loan_type)
            if count > 0:
                loan_type_distribution.append({
                    "type": loan_type.value,
                    "count": count,
                    "percentage": round(count / total_applications * 100, 2)
                })
        
        # Risk distribution
        risk_distribution = [
            {"risk_level": "High", "count": sum(1 for loan in loans if loan.risk_rating and float(loan.risk_rating) >= 0.7)},
            {"risk_level": "Medium", "count": sum(1 for loan in loans if loan.risk_rating and 0.4 <= float(loan.risk_rating) < 0.7)},
            {"risk_level": "Low", "count": sum(1 for loan in loans if loan.risk_rating and float(loan.risk_rating) < 0.4)}
        ]
        
        return LoanAnalytics(
            total_applications=total_applications,
            pending_applications=pending_applications,
            approved_applications=approved_applications,
            rejected_applications=rejected_applications,
            disbursed_loans=disbursed_loans,
            monthly_disbursements=monthly_disbursements,
            loan_type_distribution=loan_type_distribution,
            risk_distribution=risk_distribution
        )
    
    async def export_loans_report(self, format: str, status: Optional[str], loan_type: Optional[str]) -> Optional[str]:
        """Export loans report to file"""
        # This would implement actual report generation
        # For now, return a placeholder
        return f"/tmp/loans_report.{format}"
    
    # Helper methods
    async def _generate_loan_number(self) -> str:
        """Generate unique loan number"""
        timestamp = datetime.now().strftime("%Y%m%d")
        # Get count of loans today to generate sequence
        result = await self.db.execute(
            select(func.count(Loan.id)).where(
                Loan.application_date >= datetime.now().date()
            )
        )
        count = result.scalar() + 1
        
        return f"LN{timestamp}{count:04d}"
    
    async def _calculate_loan_details(self, loan: Loan):
        """Calculate loan payment details"""
        principal = float(loan.principal_amount)
        rate = float(loan.interest_rate) / 12 / 100  # Monthly rate
        term = loan.loan_term_months
        
        # Calculate monthly payment using PMT formula
        if rate > 0:
            monthly_payment = principal * (rate * (1 + rate) ** term) / ((1 + rate) ** term - 1)
        else:
            monthly_payment = principal / term
        
        total_amount = monthly_payment * term
        total_interest = total_amount - principal
        
        loan.monthly_payment = monthly_payment
        loan.total_amount = total_amount
        loan.total_interest = total_interest
        loan.remaining_balance = principal
    
    async def _create_repayment_schedule(self, loan_id: str, principal: float, annual_rate: float, term_months: int):
        """Create repayment schedule"""
        principal_amount = float(principal)
        monthly_rate = annual_rate / 12 / 100
        
        # Calculate monthly payment
        if monthly_rate > 0:
            monthly_payment = principal_amount * (monthly_rate * (1 + monthly_rate) ** term_months) / ((1 + monthly_rate) ** term_months - 1)
        else:
            monthly_payment = principal_amount / term_months
        
        # Create repayments
        current_balance = principal_amount
        
        for i in range(1, term_months + 1):
            # Calculate interest and principal portions
            interest_payment = current_balance * monthly_rate
            principal_payment = monthly_payment - interest_payment
            
            # Adjust final payment for rounding
            if i == term_months:
                principal_payment = current_balance
                monthly_payment = principal_payment + interest_payment
            
            current_balance -= principal_payment
            if current_balance < 0.01:  # Handle rounding
                current_balance = 0
            
            # Create repayment record
            due_date = datetime.now() + timedelta(days=i * 30)
            
            repayment = Repayment(
                loan_id=loan_id,
                payment_number=i,
                due_date=due_date,
                due_amount=monthly_payment,
                principal_amount=principal_payment,
                interest_amount=interest_payment,
                status=PaymentStatus.PENDING
            )
            
            self.db.add(repayment)
    
    async def _get_monthly_disbursements(self) -> List[Dict]:
        """Get monthly disbursements for the last 12 months"""
        # This would implement actual monthly data retrieval
        # For now, return placeholder data
        return [
            {"month": "2024-01", "amount": 100000, "count": 5},
            {"month": "2024-02", "amount": 150000, "count": 8},
            # Add more months...
        ]