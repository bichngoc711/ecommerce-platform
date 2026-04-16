from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import or_
import uuid
import bcrypt

from infrastructure.models.user_model import UserModel, UserRoleEnum
from infrastructure.repositories.base_repository import BaseRepository
from domain.user import User, UserRole

class UserRepository(BaseRepository[UserModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, UserModel)
    
    def find_by_email(self, email: str) -> Optional[UserModel]:
        """Find user by email"""
        return self.db.query(UserModel).filter(UserModel.email == email).first()
    
    def find_by_username(self, username: str) -> Optional[UserModel]:
        """Find user by username"""
        return self.db.query(UserModel).filter(UserModel.username == username).first()
    
    def find_by_email_or_username(self, login: str) -> Optional[UserModel]:
        """Find user by email or username"""
        return self.db.query(UserModel).filter(
            or_(UserModel.email == login, UserModel.username == login)
        ).first()
    
    def find_active_users(self) -> List[UserModel]:
        """Find all active users"""
        return self.db.query(UserModel).filter(UserModel.is_active == True).all()
    
    def find_by_role(self, role: UserRoleEnum) -> List[UserModel]:
        """Find users by role"""
        return self.db.query(UserModel).filter(UserModel.role == role).all()
    
    def create_user(self, email: str, username: str, password: str, role: UserRoleEnum = UserRoleEnum.CUSTOMER) -> Optional[UserModel]:
        """Create new user with hashed password"""
        # Check if email or username exists
        if self.find_by_email(email):
            return None
        if self.find_by_username(username):
            return None
        
        # Hash password
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        user = UserModel(
            id=str(uuid.uuid4()),
            email=email,
            username=username,
            password_hash=password_hash,
            role=role
        )
        
        self.save(user)
        return user
    
    def authenticate(self, login: str, password: str) -> Optional[UserModel]:
        """Authenticate user with email/username and password"""
        user = self.find_by_email_or_username(login)
        
        if not user or not user.is_active:
            return None
        
        if bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            # Update last login
            user.last_login = datetime.now()
            self.db.flush()
            return user
        
        return None
    
    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """Change user password"""
        user = self.find_by_id(user_id)
        if not user:
            return False
        
        if not bcrypt.checkpw(old_password.encode('utf-8'), user.password_hash.encode('utf-8')):
            return False
        
        user.password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        self.db.flush()
        return True
    
    def reset_password(self, user_id: str, new_password: str) -> bool:
        """Reset user password (admin function)"""
        user = self.find_by_id(user_id)
        if not user:
            return False
        
        user.password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        self.db.flush()
        return True
    
    def update_last_login(self, user_id: str) -> bool:
        """Update user last login time"""
        user = self.find_by_id(user_id)
        if user:
            user.last_login = datetime.now()
            self.db.flush()
            return True
        return False
    
    def deactivate_user(self, user_id: str) -> bool:
        """Deactivate user account"""
        user = self.find_by_id(user_id)
        if user:
            user.is_active = False
            self.db.flush()
            return True
        return False
    
    def activate_user(self, user_id: str) -> bool:
        """Activate user account"""
        user = self.find_by_id(user_id)
        if user:
            user.is_active = True
            self.db.flush()
            return True
        return False
    
    def to_domain(self, model: UserModel) -> User:
        """Convert model to domain entity"""
        return User(
            id=model.id,
            email=model.email,
            username=model.username,
            password_hash=model.password_hash,
            role=UserRole(model.role.value) if model.role else UserRole.CUSTOMER,
            is_active=model.is_active,
            created_at=model.created_at,
            last_login=model.last_login
        )