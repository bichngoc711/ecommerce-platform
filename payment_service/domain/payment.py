 
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid

class PaymentStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"

class PaymentMethod(Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    MOMO = "momo"
    BANK_TRANSFER = "bank_transfer"
    COD = "cod"

@dataclass
class Payment:
    id: Optional[str] = None
    user_id: str = ""
    order_id: Optional[str] = None
    amount: float = 0.0
    currency: str = "USD"
    payment_method: PaymentMethod = PaymentMethod.CREDIT_CARD
    status: PaymentStatus = PaymentStatus.PENDING
    gateway_payment_id: Optional[str] = None
    gateway_response: Optional[dict] = None
    description: Optional[str] = None
    meta_data: dict = field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'order_id': self.order_id,
            'amount': self.amount,
            'currency': self.currency,
            'payment_method': self.payment_method.value,
            'status': self.status.value,
            'gateway_payment_id': self.gateway_payment_id,
            'description': self.description,
            'metadata': self.metadata,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
    
    def can_refund(self) -> bool:
        return self.status in [PaymentStatus.COMPLETED, PaymentStatus.PARTIALLY_REFUNDED]
    
    def can_cancel(self) -> bool:
        return self.status in [PaymentStatus.PENDING, PaymentStatus.PROCESSING]
    
    def mark_completed(self, gateway_payment_id: str = None, gateway_response: dict = None):
        self.status = PaymentStatus.COMPLETED
        self.gateway_payment_id = gateway_payment_id
        self.gateway_response = gateway_response
        self.completed_at = datetime.now()
        self.updated_at = datetime.now()
    
    def mark_failed(self, gateway_response: dict = None):
        self.status = PaymentStatus.FAILED
        self.gateway_response = gateway_response
        self.updated_at = datetime.now()
    
    def mark_cancelled(self):
        self.status = PaymentStatus.CANCELLED
        self.updated_at = datetime.now()