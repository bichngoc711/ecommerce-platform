from sqlalchemy import Column, String, DateTime, Enum, JSON, Index
from sqlalchemy.sql import func
from infrastructure.database import Base
import enum

class StaffRoleEnum(str, enum.Enum):
    SUPPORT = "support"
    SALES = "sales"
    WAREHOUSE = "warehouse"
    CONTENT = "content"
    MANAGER = "manager"

class StaffStatusEnum(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ON_LEAVE = "on_leave"
    TERMINATED = "terminated"

class StaffModel(Base):
    __tablename__ = 'staff'
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), unique=True, nullable=False, index=True)
    employee_id = Column(String(50), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=True)
    department = Column(String(100), nullable=False)
    position = Column(String(100), nullable=False)
    role = Column(Enum(StaffRoleEnum), default=StaffRoleEnum.SUPPORT, nullable=False)
    status = Column(Enum(StaffStatusEnum), default=StaffStatusEnum.ACTIVE, nullable=False)
    permissions = Column(JSON, default=list)
    manager_id = Column(String(36), nullable=True)
    hire_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    __table_args__ = (
        Index('idx_staff_email', 'email'),
        Index('idx_staff_status', 'status'),
    )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'employee_id': self.employee_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'department': self.department,
            'position': self.position,
            'role': self.role.value if self.role else None,
            'status': self.status.value if self.status else None,
            'permissions': self.permissions,
            'manager_id': self.manager_id,
            'hire_date': self.hire_date.isoformat() if self.hire_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }