from typing import Optional, List, Dict
from datetime import datetime
from infrastructure.database import get_db
from infrastructure.repositories.staff_repository import StaffRepository
from infrastructure.models.staff_model import StaffRoleEnum, StaffStatusEnum
import uuid

class StaffService:
    
    @staticmethod
    def create_staff(user_id: str, email: str, first_name: str, last_name: str,
                     department: str, position: str, role: str = 'support') -> Optional[Dict]:
        """Create new staff member"""
        with get_db() as db:
            repo = StaffRepository(db)
            
            existing = repo.find_by_email(email)
            if existing:
                return None
            
            try:
                role_enum = StaffRoleEnum(role)
            except ValueError:
                role_enum = StaffRoleEnum.SUPPORT
            
            staff = repo.create_staff(user_id, email, first_name, last_name, 
                                      department, position, role_enum)
            return staff.to_dict()
    
    @staticmethod
    def get_staff_by_user_id(user_id: str) -> Optional[Dict]:
        """Get staff by user_id"""
        with get_db() as db:
            repo = StaffRepository(db)
            staff = repo.find_by_user_id(user_id)
            return staff.to_dict() if staff else None
    
    @staticmethod
    def get_staff_by_employee_id(employee_id: str) -> Optional[Dict]:
        """Get staff by employee_id"""
        with get_db() as db:
            repo = StaffRepository(db)
            staff = repo.find_by_employee_id(employee_id)
            return staff.to_dict() if staff else None
    
    @staticmethod
    def get_all_staff(skip: int = 0, limit: int = 50, 
                      department: str = None) -> List[Dict]:
        """Get all staff members"""
        with get_db() as db:
            repo = StaffRepository(db)
            
            if department:
                staff_list = repo.find_by_department(department)
            else:
                staff_list = repo.find_active_staff(skip, limit)
            
            return [s.to_dict() for s in staff_list]
    
    @staticmethod
    def update_staff(staff_id: str, data: Dict) -> Optional[Dict]:
        """Update staff information"""
        with get_db() as db:
            repo = StaffRepository(db)
            staff = repo.find_by_id(staff_id)
            
            if not staff:
                return None
            
            updated = repo.update_staff(staff_id, **data)
            return updated.to_dict() if updated else None
    
    @staticmethod
    def update_staff_status(staff_id: str, status: str) -> Optional[Dict]:
        """Update staff status"""
        with get_db() as db:
            repo = StaffRepository(db)
            staff = repo.find_by_id(staff_id)
            
            if not staff:
                return None
            
            try:
                status_enum = StaffStatusEnum(status)
            except ValueError:
                return None
            
            updated = repo.update_status(staff_id, status_enum)
            return updated.to_dict() if updated else None
    
    @staticmethod
    def get_staff_by_role(role: str) -> List[Dict]:
        """Get staff by role"""
        with get_db() as db:
            repo = StaffRepository(db)
            staff_list = repo.find_all()
            
            try:
                role_enum = StaffRoleEnum(role)
                return [s.to_dict() for s in staff_list if s.role == role_enum]
            except ValueError:
                return []
    
    @staticmethod
    def get_staff_permissions(staff_id: str) -> List[str]:
        """Get staff permissions"""
        with get_db() as db:
            repo = StaffRepository(db)
            staff = repo.find_by_id(staff_id)
            return staff.permissions if staff else []
    
    @staticmethod
    def update_staff_permissions(staff_id: str, permissions: List[str]) -> Optional[Dict]:
        """Update staff permissions"""
        with get_db() as db:
            repo = StaffRepository(db)
            updated = repo.update_staff(staff_id, permissions=permissions)
            return updated.to_dict() if updated else None