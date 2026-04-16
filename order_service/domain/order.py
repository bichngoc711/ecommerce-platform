 
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from .order_status import OrderStatus
from .order_item import OrderItem
from .shipping import ShippingInfo
import uuid

@dataclass
class Order:
    id: Optional[str] = None
    user_id: str = ""
    order_number: str = ""
    items: List[OrderItem] = field(default_factory=list)
    subtotal: float = 0.0
    discount_amount: float = 0.0
    shipping_fee: float = 0.0
    tax_amount: float = 0.0
    total_amount: float = 0.0
    status: OrderStatus = OrderStatus.PENDING
    shipping_info: Optional[ShippingInfo] = None
    payment_id: Optional[str] = None
    payment_status: str = "pending"
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.order_number:
            self.order_number = f"ORD-{datetime.now().strftime('%Y%m%d')}-{self.id[:8].upper()}"
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'order_number': self.order_number,
            'items': [item.to_dict() for item in self.items],
            'subtotal': self.subtotal,
            'discount_amount': self.discount_amount,
            'shipping_fee': self.shipping_fee,
            'tax_amount': self.tax_amount,
            'total_amount': self.total_amount,
            'status': self.status.value,
            'shipping_info': self.shipping_info.to_dict() if self.shipping_info else None,
            'payment_id': self.payment_id,
            'payment_status': self.payment_status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'confirmed_at': self.confirmed_at.isoformat() if self.confirmed_at else None,
            'shipped_at': self.shipped_at.isoformat() if self.shipped_at else None,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None,
            'cancelled_at': self.cancelled_at.isoformat() if self.cancelled_at else None
        }
    
    def calculate_totals(self):
        """Calculate order totals"""
        self.subtotal = sum(item.total_price for item in self.items)
        self.total_amount = self.subtotal - self.discount_amount + self.shipping_fee + self.tax_amount
        if self.total_amount < 0:
            self.total_amount = 0.0
    
    def can_cancel(self) -> bool:
        """Check if order can be cancelled"""
        return self.status in [OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PROCESSING]
    
    def confirm(self) -> bool:
        """Confirm order"""
        if OrderStatus.can_transition(self.status, OrderStatus.CONFIRMED):
            self.status = OrderStatus.CONFIRMED
            self.confirmed_at = datetime.now()
            self.updated_at = datetime.now()
            return True
        return False
    
    def process(self) -> bool:
        """Start processing order"""
        if OrderStatus.can_transition(self.status, OrderStatus.PROCESSING):
            self.status = OrderStatus.PROCESSING
            self.updated_at = datetime.now()
            return True
        return False
    
    def ship(self) -> bool:
        """Mark order as shipped"""
        if OrderStatus.can_transition(self.status, OrderStatus.SHIPPED):
            self.status = OrderStatus.SHIPPED
            self.shipped_at = datetime.now()
            self.updated_at = datetime.now()
            return True
        return False
    
    def deliver(self) -> bool:
        """Mark order as delivered"""
        if OrderStatus.can_transition(self.status, OrderStatus.DELIVERED):
            self.status = OrderStatus.DELIVERED
            self.delivered_at = datetime.now()
            self.updated_at = datetime.now()
            return True
        return False
    
    def cancel(self, reason: str = "") -> bool:
        """Cancel order"""
        if self.can_cancel():
            self.status = OrderStatus.CANCELLED
            self.cancelled_at = datetime.now()
            self.updated_at = datetime.now()
            if reason:
                self.notes = f"Cancelled: {reason}"
            return True
        return False