from sqlalchemy import Column, String, Float, DateTime, Enum, JSON, ForeignKey, Text
from sqlalchemy.sql import func
from infrastructure.database import Base
import enum

class RefundStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class RefundReasonEnum(str, enum.Enum):
    DUPLICATE = "duplicate"
    FRAUDULENT = "fraudulent"
    REQUESTED_BY_CUSTOMER = "requested_by_customer"
    PRODUCT_DEFECTIVE = "product_defective"
    PRODUCT_NOT_RECEIVED = "product_not_received"
    OTHER = "other"

class RefundModel(Base):
    __tablename__ = 'refunds'
    
    id = Column(String(36), primary_key=True)
    payment_id = Column(String(36), ForeignKey('payments.id', ondelete='CASCADE'), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    reason = Column(Enum(RefundReasonEnum), default=RefundReasonEnum.REQUESTED_BY_CUSTOMER, nullable=False)
    reason_description = Column(Text, nullable=True)
    status = Column(Enum(RefundStatusEnum), default=RefundStatusEnum.PENDING, nullable=False)
    gateway_refund_id = Column(String(255), nullable=True)
    gateway_response = Column(JSON, nullable=True)
    created_by = Column(String(36), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'payment_id': self.payment_id,
            'amount': self.amount,
            'reason': self.reason.value if self.reason else None,
            'reason_description': self.reason_description,
            'status': self.status.value if self.status else None,
            'gateway_refund_id': self.gateway_refund_id,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }