 
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum

class ShippingStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    FAILED = "failed"
    RETURNED = "returned"

@dataclass
class ShippingInfo:
    id: Optional[str] = None
    order_id: Optional[str] = None
    recipient_name: str = ""
    phone: str = ""
    email: Optional[str] = None
    address_line1: str = ""
    address_line2: Optional[str] = None
    city: str = ""
    state: str = ""
    country: str = ""
    postal_code: str = ""
    carrier: Optional[str] = None
    tracking_number: Optional[str] = None
    shipping_method: str = "standard"
    estimated_delivery: Optional[datetime] = None
    status: ShippingStatus = ShippingStatus.PENDING
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'recipient_name': self.recipient_name,
            'phone': self.phone,
            'email': self.email,
            'address': {
                'line1': self.address_line1,
                'line2': self.address_line2,
                'city': self.city,
                'state': self.state,
                'country': self.country,
                'postal_code': self.postal_code
            },
            'carrier': self.carrier,
            'tracking_number': self.tracking_number,
            'shipping_method': self.shipping_method,
            'estimated_delivery': self.estimated_delivery.isoformat() if self.estimated_delivery else None,
            'status': self.status.value,
            'shipped_at': self.shipped_at.isoformat() if self.shipped_at else None,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None
        }