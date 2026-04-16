from typing import Optional, List, Dict
from datetime import datetime
from infrastructure.database import get_db
from infrastructure.repositories.admin_repository import AdminRepository
from infrastructure.models.admin_model import AdminRoleEnum
import uuid

class AdminService:
    
    @staticmethod
    def create_admin(user_id: str, username: str, email: str,
                     first_name: str, last_name: str, 
                     role: str = 'admin') -> Optional[Dict]:
        """Create new admin"""
        with get_db() as db:
            repo = AdminRepository(db)
            
            existing = repo.find_by_email(email)
            if existing:
                return None
            
            existing = repo.find_by_username(username)
            if existing:
                return None
            
            try:
                role_enum = AdminRoleEnum(role)
            except ValueError:
                role_enum = AdminRoleEnum.ADMIN
            
            admin = repo.create_admin(user_id, username, email, 
                                      first_name, last_name, role_enum)
            return admin.to_dict()
    
    @staticmethod
    def get_admin_by_user_id(user_id: str) -> Optional[Dict]:
        """Get admin by user_id"""
        with get_db() as db:
            repo = AdminRepository(db)
            admin = repo.find_by_user_id(user_id)
            return admin.to_dict() if admin else None
    
    @staticmethod
    def get_admin_by_username(username: str) -> Optional[Dict]:
        """Get admin by username"""
        with get_db() as db:
            repo = AdminRepository(db)
            admin = repo.find_by_username(username)
            return admin.to_dict() if admin else None
    
    @staticmethod
    def get_all_admins() -> List[Dict]:
        """Get all admins"""
        with get_db() as db:
            repo = AdminRepository(db)
            admins = repo.find_active_admins()
            return [a.to_dict() for a in admins]
    
    @staticmethod
    def update_admin(admin_id: str, data: Dict) -> Optional[Dict]:
        """Update admin information"""
        with get_db() as db:
            repo = AdminRepository(db)
            admin = repo.find_by_id(admin_id)
            
            if not admin:
                return None
            
            updated = repo.update_admin(admin_id, **data)
            return updated.to_dict() if updated else None
    
    @staticmethod
    def toggle_admin_status(admin_id: str) -> Optional[Dict]:
        """Toggle admin active status"""
        with get_db() as db:
            repo = AdminRepository(db)
            admin = repo.toggle_status(admin_id)
            return admin.to_dict() if admin else None
    
    @staticmethod
    def update_last_login(admin_id: str, ip: str = None) -> Optional[Dict]:
        """Update admin last login"""
        with get_db() as db:
            repo = AdminRepository(db)
            admin = repo.update_last_login(admin_id, ip)
            return admin.to_dict() if admin else None
    
    @staticmethod
    def check_permission(admin_id: str, permission: str) -> bool:
        """Check if admin has permission"""
        with get_db() as db:
            repo = AdminRepository(db)
            admin = repo.find_by_id(admin_id)
            
            if not admin:
                return False
            
            if admin.role == AdminRoleEnum.SUPER_ADMIN:
                return True
            
            return permission in (admin.permissions or [])