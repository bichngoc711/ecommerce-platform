 
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List
import uuid

class StaffRole(Enum):
    SUPPORT = "support"
    SALES = "sales"
    WAREHOUSE = "warehouse"
    CONTENT = "content"
    MANAGER = "manager"

class StaffStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ON_LEAVE = "on_leave"
    TERMINATED = "terminated"

@dataclass
class Staff:
    id: Optional[str] = None
    user_id: str = ""
    employee_id: str = ""
    email: str = ""
    first_name: str = ""
    last_name: str = ""
    phone: Optional[str] = None
    department: str = ""
    position: str = ""
    role: StaffRole = StaffRole.SUPPORT
    status: StaffStatus = StaffStatus.ACTIVE
    permissions: List[str] = field(default_factory=list)
    manager_id: Optional[str] = None
    hire_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.employee_id:
            self.employee_id = f"EMP{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:4].upper()}"
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'employee_id': self.employee_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.get_full_name(),
            'phone': self.phone,
            'department': self.department,
            'position': self.position,
            'role': self.role.value,
            'status': self.status.value,
            'permissions': self.permissions,
            'manager_id': self.manager_id,
            'hire_date': self.hire_date.isoformat() if self.hire_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()
    
    def has_permission(self, permission: str) -> bool:
        return permission in self.permissions
    
    def is_active(self) -> bool:
        return self.status == StaffStatus.ACTIVE