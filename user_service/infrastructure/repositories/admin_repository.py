from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import uuid

from infrastructure.models.admin_model import AdminModel, AdminRoleEnum
from infrastructure.repositories.base_repository import BaseRepository

class AdminRepository(BaseRepository[AdminModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, AdminModel)
    
    def find_by_user_id(self, user_id: str) -> Optional[AdminModel]:
        return self.db.query(AdminModel)\
            .filter(AdminModel.user_id == user_id)\
            .first()
    
    def find_by_username(self, username: str) -> Optional[AdminModel]:
        return self.db.query(AdminModel)\
            .filter(AdminModel.username == username)\
            .first()
    
    def find_by_email(self, email: str) -> Optional[AdminModel]:
        return self.db.query(AdminModel)\
            .filter(AdminModel.email == email)\
            .first()
    
    def find_active_admins(self) -> List[AdminModel]:
        return self.db.query(AdminModel)\
            .filter(AdminModel.is_active == True)\
            .all()
    
    def create_admin(self, user_id: str, username: str, email: str, 
                     first_name: str, last_name: str, role: AdminRoleEnum = AdminRoleEnum.ADMIN) -> AdminModel:
        admin = AdminModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role
        )
        self.save(admin)
        return admin
    
    def update_admin(self, admin_id: str, **kwargs) -> Optional[AdminModel]:
        admin = self.find_by_id(admin_id)
        if not admin:
            return None
        
        allowed_fields = ['first_name', 'last_name', 'role', 'permissions', 'is_active']
        
        for key, value in kwargs.items():
            if key in allowed_fields and value is not None:
                if key == 'role' and not isinstance(value, AdminRoleEnum):
                    value = AdminRoleEnum(value)
                setattr(admin, key, value)
        
        admin.updated_at = datetime.now()
        self.db.flush()
        return admin
    
    def update_last_login(self, admin_id: str, ip: str = None) -> Optional[AdminModel]:
        admin = self.find_by_id(admin_id)
        if admin:
            admin.last_login = datetime.now()
            if ip:
                admin.last_ip = ip
            self.db.flush()
        return admin
    
    def toggle_status(self, admin_id: str) -> Optional[AdminModel]:
        admin = self.find_by_id(admin_id)
        if admin:
            admin.is_active = not admin.is_active
            admin.updated_at = datetime.now()
            self.db.flush()
        return admin