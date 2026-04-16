from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional

class ReservationStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    COMMITTED = "committed"

@dataclass
class Reservation:
    id: Optional[str] = None
    order_id: str = ""
    product_id: str = ""
    variant_id: Optional[str] = None
    warehouse_id: str = ""
    quantity: int = 0
    status: ReservationStatus = ReservationStatus.PENDING
    created_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    committed_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now()
        if not self.expires_at:
            self.expires_at = datetime.now() + timedelta(minutes=30)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'warehouse_id': self.warehouse_id,
            'quantity': self.quantity,
            'status': self.status.value,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'confirmed_at': self.confirmed_at.isoformat() if self.confirmed_at else None,
            'committed_at': self.committed_at.isoformat() if self.committed_at else None
        }
    
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at
    
    def confirm(self) -> bool:
        if self.status != ReservationStatus.PENDING or self.is_expired():
            return False
        self.status = ReservationStatus.CONFIRMED
        self.confirmed_at = datetime.now()
        return True
    
    def cancel(self) -> bool:
        if self.status in [ReservationStatus.COMMITTED, ReservationStatus.EXPIRED]:
            return False
        self.status = ReservationStatus.CANCELLED
        return True
    
    def commit(self) -> bool:
        if self.status != ReservationStatus.CONFIRMED:
            return False
        self.status = ReservationStatus.COMMITTED
        self.committed_at = datetime.now()
        return True