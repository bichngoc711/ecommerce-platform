from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List
import uuid

class AdminRole(Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MODERATOR = "moderator"
    ANALYST = "analyst"

class AdminPermission(Enum):
    MANAGE_USERS = "manage_users"
    MANAGE_PRODUCTS = "manage_products"
    MANAGE_ORDERS = "manage_orders"
    MANAGE_PAYMENTS = "manage_payments"
    MANAGE_STAFF = "manage_staff"
    MANAGE_SETTINGS = "manage_settings"
    VIEW_ANALYTICS = "view_analytics"
    VIEW_LOGS = "view_logs"

@dataclass
class Admin:
    id: Optional[str] = None
    user_id: str = ""
    username: str = ""
    email: str = ""
    first_name: str = ""
    last_name: str = ""
    role: AdminRole = AdminRole.ADMIN
    permissions: List[str] = field(default_factory=list)
    is_active: bool = True
    last_login: Optional[datetime] = None
    last_ip: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.permissions:
            self.permissions = self._get_default_permissions()
    
    def _get_default_permissions(self) -> List[str]:
        """Get default permissions based on role"""
        permission_map = {
            AdminRole.SUPER_ADMIN: [p.value for p in AdminPermission],
            AdminRole.ADMIN: [
                AdminPermission.MANAGE_USERS.value,
                AdminPermission.MANAGE_PRODUCTS.value,
                AdminPermission.MANAGE_ORDERS.value,
                AdminPermission.VIEW_ANALYTICS.value
            ],
            AdminRole.MODERATOR: [
                AdminPermission.MANAGE_PRODUCTS.value
            ],
            AdminRole.ANALYST: [
                AdminPermission.VIEW_ANALYTICS.value,
                AdminPermission.VIEW_LOGS.value
            ]
        }
        return permission_map.get(self.role, [])
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.get_full_name(),
            'role': self.role.value,
            'permissions': self.permissions,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'last_ip': self.last_ip,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()
    
    def has_permission(self, permission: str) -> bool:
        if self.role == AdminRole.SUPER_ADMIN:
            return True
        return permission in self.permissions
    
    def has_any_permission(self, permissions: List[str]) -> bool:
        return any(self.has_permission(p) for p in permissions)
    
    def has_all_permissions(self, permissions: List[str]) -> bool:
        return all(self.has_permission(p) for p in permissions) 
