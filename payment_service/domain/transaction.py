from sqlalchemy import Column, String, Float, DateTime, Enum, JSON, ForeignKey
from sqlalchemy.sql import func  # THÊM DÒNG NÀY
from infrastructure.database import Base
import enum

class TransactionStatusEnum(str, enum.Enum):
    INITIATED = "initiated"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TransactionTypeEnum(str, enum.Enum):
    PAYMENT = "payment"
    REFUND = "refund"
    AUTHORIZATION = "authorization"
    CAPTURE = "capture"
    VOID = "void"

class TransactionModel(Base):
    __tablename__ = 'transactions'
    
    id = Column(String(36), primary_key=True)
    payment_id = Column(String(36), ForeignKey('payments.id', ondelete='CASCADE'), nullable=False, index=True)
    transaction_type = Column(Enum(TransactionTypeEnum), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    status = Column(Enum(TransactionStatusEnum), default=TransactionStatusEnum.INITIATED, nullable=False)
    gateway_transaction_id = Column(String(255), nullable=True)
    gateway_response = Column(JSON, nullable=True)
    error_message = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    completed_at = Column(DateTime, nullable=True)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'payment_id': self.payment_id,
            'transaction_type': self.transaction_type.value if self.transaction_type else None,
            'amount': self.amount,
            'currency': self.currency,
            'status': self.status.value if self.status else None,
            'gateway_transaction_id': self.gateway_transaction_id,
            'error_message': self.error_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }