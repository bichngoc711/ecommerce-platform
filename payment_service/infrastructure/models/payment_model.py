from sqlalchemy import Column, String, Float, DateTime, Enum, JSON, Index
from sqlalchemy.sql import func
from infrastructure.database import Base
import enum

class PaymentStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"

class PaymentMethodEnum(str, enum.Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    MOMO = "momo"
    BANK_TRANSFER = "bank_transfer"
    COD = "cod"

class PaymentModel(Base):
    __tablename__ = 'payments'
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), nullable=False, index=True)
    order_id = Column(String(36), nullable=True, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    payment_method = Column(Enum(PaymentMethodEnum), nullable=False)
    status = Column(Enum(PaymentStatusEnum), default=PaymentStatusEnum.PENDING, nullable=False, index=True)
    gateway_payment_id = Column(String(255), nullable=True)
    gateway_response = Column(JSON, nullable=True)
    description = Column(String(500), nullable=True)
    meta_data = Column(JSON, default=dict)  # ĐỔI TÊN TỪ metadata
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        Index('idx_payments_user_id', 'user_id'),
        Index('idx_payments_order_id', 'order_id'),
        Index('idx_payments_status', 'status'),
    )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'order_id': self.order_id,
            'amount': self.amount,
            'currency': self.currency,
            'payment_method': self.payment_method.value if self.payment_method else None,
            'status': self.status.value if self.status else None,
            'gateway_payment_id': self.gateway_payment_id,
            'description': self.description,
            'meta_data': self.meta_data,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }