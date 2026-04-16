from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import Optional

class UserRole(Enum):
    CUSTOMER = "customer"
    STAFF = "staff"
    ADMIN = "admin"

@dataclass
class User:
    id: Optional[str] = None
    email: str = ""
    username: str = ""
    password_hash: str = ""
    role: UserRole = UserRole.CUSTOMER
    is_active: bool = True
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'role': self.role.value,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def has_role(self, role: UserRole) -> bool:
        return self.role == role
    
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN
    
    def is_staff(self) -> bool:
        return self.role in [UserRole.STAFF, UserRole.ADMIN]