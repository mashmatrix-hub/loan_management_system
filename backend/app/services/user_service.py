"""
User service for business logic
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from typing import Optional
from datetime import datetime

from app.models.user import User, UserRole
from app.schemas import UserCreate, UserUpdate, UserResponse
from app.core.security import get_password_hash, verify_password
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class UserService:
    """Service for user-related operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_user(self, user_data: UserCreate) -> UserResponse:
        """Create a new user"""
        # Check if user already exists
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Validate role
        try:
            user_role = UserRole(user_data.role)
        except ValueError:
            raise ValueError(f"Invalid user role: {user_data.role}")
        
        # Create user
        user = User(
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone=user_data.phone,
            role=user_role,
            company_name=user_data.company_name,
            business_type=user_data.business_type,
            registration_number=user_data.registration_number,
            tax_id=user_data.tax_id,
            address=user_data.address,
            city=user_data.city,
            state=user_data.state,
            zip_code=user_data.zip_code,
            country=user_data.country,
            date_of_birth=user_data.date_of_birth
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        """Get user by ID"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if user:
            return user
        return None
    
    async def get_user_by_email(self, email: str) -> Optional[UserResponse]:
        """Get user by email"""
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if user:
            return user
        return None
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[UserResponse]:
        """Update user information"""
        # Build update data
        update_data = {}
        for field, value in user_data.dict(exclude_unset=True).items():
            if hasattr(User, field):
                update_data[field] = value
        
        if not update_data:
            # Get current user data
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            return user
        
        # Update user
        update_data["updated_at"] = datetime.utcnow()
        
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(**update_data)
        )
        await self.db.commit()
        
        # Get updated user
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        return user
    
    async def deactivate_user(self, user_id: str) -> bool:
        """Deactivate user account"""
        result = await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_active=False)
        )
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def activate_user(self, user_id: str) -> bool:
        """Activate user account"""
        result = await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_active=True)
        )
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def verify_user(self, user_id: str) -> bool:
        """Verify user email"""
        result = await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_verified=True)
        )
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def change_password(self, user_id: str, new_password: str) -> bool:
        """Change user password"""
        password_hash = get_password_hash(new_password)
        
        result = await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(password_hash=password_hash)
        )
        await self.db.commit()
        
        return result.rowcount > 0
    
    async def get_users_by_role(self, role: UserRole, limit: int = 100) -> list:
        """Get users by role"""
        result = await self.db.execute(
            select(User)
            .where(User.role == role)
            .limit(limit)
        )
        users = result.scalars().all()
        
        return users
    
    async def search_users(self, query: str, limit: int = 20) -> list:
        """Search users by name or email"""
        result = await self.db.execute(
            select(User)
            .where(
                (User.first_name.ilike(f"%{query}%")) |
                (User.last_name.ilike(f"%{query}%")) |
                (User.email.ilike(f"%{query}%")) |
                (User.company_name.ilike(f"%{query}%"))
            )
            .limit(limit)
        )
        users = result.scalars().all()
        
        return users
    
    async def get_user_statistics(self) -> dict:
        """Get user statistics"""
        # Total users by role
        result = await self.db.execute(
            select(User.role, User.is_active)
        )
        users = result.all()
        
        stats = {
            "total_users": len(users),
            "active_users": sum(1 for user in users if user[1]),
            "inactive_users": sum(1 for user in users if not user[1]),
            "admin_users": sum(1 for user in users if user[0] == UserRole.ADMIN),
            "business_users": sum(1 for user in users if user[0] == UserRole.BUSINESS),
            "individual_users": sum(1 for user in users if user[0] == UserRole.INDIVIDUAL)
        }
        
        return stats
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if user and verify_password(password, user.password_hash):
            return user
        
        return None