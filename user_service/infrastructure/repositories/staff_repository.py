from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import uuid

from infrastructure.models.staff_model import StaffModel, StaffRoleEnum, StaffStatusEnum
from infrastructure.repositories.base_repository import BaseRepository

class StaffRepository(BaseRepository[StaffModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, StaffModel)
    
    def find_by_user_id(self, user_id: str) -> Optional[StaffModel]:
        return self.db.query(StaffModel)\
            .filter(StaffModel.user_id == user_id)\
            .first()
    
    def find_by_email(self, email: str) -> Optional[StaffModel]:
        return self.db.query(StaffModel)\
            .filter(StaffModel.email == email)\
            .first()
    
    def find_by_employee_id(self, employee_id: str) -> Optional[StaffModel]:
        return self.db.query(StaffModel)\
            .filter(StaffModel.employee_id == employee_id)\
            .first()
    
    def find_active_staff(self, skip: int = 0, limit: int = 100) -> List[StaffModel]:
        return self.db.query(StaffModel)\
            .filter(StaffModel.status == StaffStatusEnum.ACTIVE)\
            .offset(skip).limit(limit)\
            .all()
    
    def find_by_department(self, department: str) -> List[StaffModel]:
        return self.db.query(StaffModel)\
            .filter(StaffModel.department == department)\
            .all()
    
    def create_staff(self, user_id: str, email: str, first_name: str, last_name: str,
                     department: str, position: str, role: StaffRoleEnum = StaffRoleEnum.SUPPORT) -> StaffModel:
        staff = StaffModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            employee_id=f"EMP{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:4].upper()}",
            email=email,
            first_name=first_name,
            last_name=last_name,
            department=department,
            position=position,
            role=role,
            hire_date=datetime.now()
        )
        self.save(staff)
        return staff
    
    def update_staff(self, staff_id: str, **kwargs) -> Optional[StaffModel]:
        staff = self.find_by_id(staff_id)
        if not staff:
            return None
        
        allowed_fields = ['first_name', 'last_name', 'phone', 'department', 
                         'position', 'role', 'permissions', 'manager_id']
        
        for key, value in kwargs.items():
            if key in allowed_fields and value is not None:
                if key == 'role' and not isinstance(value, StaffRoleEnum):
                    value = StaffRoleEnum(value)
                setattr(staff, key, value)
        
        staff.updated_at = datetime.now()
        self.db.flush()
        return staff
    
    def update_status(self, staff_id: str, status: StaffStatusEnum) -> Optional[StaffModel]:
        staff = self.find_by_id(staff_id)
        if staff:
            staff.status = status
            staff.updated_at = datetime.now()
            self.db.flush()
        return staff