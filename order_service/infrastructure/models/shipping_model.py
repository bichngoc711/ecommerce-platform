 
from sqlalchemy import Column, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from infrastructure.database import Base
import enum

class ShippingStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    IN_TRANSIT = "in_transit"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    FAILED = "failed"
    RETURNED = "returned"

class ShippingModel(Base):
    __tablename__ = 'shipping'
    
    id = Column(String(36), primary_key=True)
    order_id = Column(String(36), ForeignKey('orders.id', ondelete='CASCADE'), unique=True, nullable=False)
    recipient_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(255), nullable=True)
    address_line1 = Column(String(255), nullable=False)
    address_line2 = Column(String(255), nullable=True)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    postal_code = Column(String(20), nullable=False)
    carrier = Column(String(100), nullable=True)
    tracking_number = Column(String(100), nullable=True, index=True)
    shipping_method = Column(String(50), default="standard")
    estimated_delivery = Column(DateTime, nullable=True)
    status = Column(Enum(ShippingStatusEnum), default=ShippingStatusEnum.PENDING, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    shipped_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    
    order = relationship("OrderModel", back_populates="shipping")
    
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
            'status': self.status.value if self.status else None,
            'shipped_at': self.shipped_at.isoformat() if self.shipped_at else None,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None
        }