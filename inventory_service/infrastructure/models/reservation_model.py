 
from sqlalchemy import Column, String, Integer, DateTime, Enum, Index
from sqlalchemy.sql import func
from infrastructure.database import Base
import enum

class ReservationStatusEnum(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    EXPIRED = "expired"
    CANCELLED = "cancelled"
    COMMITTED = "committed"

class ReservationModel(Base):
    __tablename__ = 'reservations'
    
    id = Column(String(36), primary_key=True)
    order_id = Column(String(36), nullable=False)
    product_id = Column(String(36), nullable=False)
    variant_id = Column(String(36), nullable=True)
    warehouse_id = Column(String(36), nullable=False)
    quantity = Column(Integer, nullable=False)
    status = Column(Enum(ReservationStatusEnum), default=ReservationStatusEnum.PENDING, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    expires_at = Column(DateTime, nullable=False)
    confirmed_at = Column(DateTime, nullable=True)
    committed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    
    # Indexes
    __table_args__ = (
        Index('idx_reservation_order_id', 'order_id'),
        Index('idx_reservation_product_id', 'product_id'),
        Index('idx_reservation_status', 'status'),
        Index('idx_reservation_expires_at', 'expires_at'),
    )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'warehouse_id': self.warehouse_id,
            'quantity': self.quantity,
            'status': self.status.value if self.status else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'confirmed_at': self.confirmed_at.isoformat() if self.confirmed_at else None,
            'committed_at': self.committed_at.isoformat() if self.committed_at else None,
            'cancelled_at': self.cancelled_at.isoformat() if self.cancelled_at else None
        }