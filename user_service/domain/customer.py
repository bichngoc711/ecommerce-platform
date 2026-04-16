from dataclasses import dataclass, field
from datetime import datetime, date
from enum import Enum
from typing import Optional, List
import uuid
from .address import Address

class CustomerStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    DELETED = "deleted"

@dataclass
class Customer:
    id: Optional[str] = None
    user_id: str = ""
    email: str = ""
    first_name: str = ""
    last_name: str = ""
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    avatar_url: Optional[str] = None
    status: CustomerStatus = CustomerStatus.ACTIVE
    addresses: List[Address] = field(default_factory=list)
    loyalty_points: int = 0
    total_orders: int = 0
    total_spent: float = 0.0
    preferences: dict = field(default_factory=dict)
    meta_data: dict = field(default_factory=dict)  # ĐỔI TÊN
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    last_order_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.get_full_name(),
            'phone': self.phone,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'gender': self.gender,
            'avatar_url': self.avatar_url,
            'status': self.status.value,
            'addresses': [addr.to_dict() for addr in self.addresses],
            'loyalty_points': self.loyalty_points,
            'total_orders': self.total_orders,
            'total_spent': self.total_spent,
            'preferences': self.preferences,
            'meta_data': self.meta_data,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_order_at': self.last_order_at.isoformat() if self.last_order_at else None
        }
    
    def get_full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_default_address(self) -> Optional[Address]:
        for addr in self.addresses:
            if addr.is_default:
                return addr
        return self.addresses[0] if self.addresses else None
    
    def add_loyalty_points(self, points: int):
        self.loyalty_points += points
    
    def is_active(self) -> bool:
        return self.status == CustomerStatus.ACTIVE