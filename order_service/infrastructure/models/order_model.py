 
from sqlalchemy import Column, String, Float, DateTime, Enum, Text, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from infrastructure.database import Base
import enum

class OrderStatusEnum(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    FAILED = "failed"

class OrderModel(Base):
    __tablename__ = 'orders'
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    subtotal = Column(Float, default=0.0)
    discount_amount = Column(Float, default=0.0)
    shipping_fee = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    total_amount = Column(Float, default=0.0)
    status = Column(Enum(OrderStatusEnum), default=OrderStatusEnum.PENDING, nullable=False, index=True)
    payment_id = Column(String(36), nullable=True)
    payment_status = Column(String(50), default="pending")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    confirmed_at = Column(DateTime, nullable=True)
    shipped_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    
    items = relationship("OrderItemModel", back_populates="order", cascade="all, delete-orphan")
    shipping = relationship("ShippingModel", back_populates="order", uselist=False, cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_orders_user_id', 'user_id'),
        Index('idx_orders_status', 'status'),
        Index('idx_orders_created_at', 'created_at'),
    )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'order_number': self.order_number,
            'items': [item.to_dict() for item in self.items] if self.items else [],
            'subtotal': self.subtotal,
            'discount_amount': self.discount_amount,
            'shipping_fee': self.shipping_fee,
            'tax_amount': self.tax_amount,
            'total_amount': self.total_amount,
            'status': self.status.value if self.status else None,
            'shipping_info': self.shipping.to_dict() if self.shipping else None,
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