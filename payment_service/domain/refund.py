 
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid

class RefundStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class RefundReason(Enum):
    DUPLICATE = "duplicate"
    FRAUDULENT = "fraudulent"
    REQUESTED_BY_CUSTOMER = "requested_by_customer"
    PRODUCT_DEFECTIVE = "product_defective"
    PRODUCT_NOT_RECEIVED = "product_not_received"
    OTHER = "other"

@dataclass
class Refund:
    id: Optional[str] = None
    payment_id: str = ""
    amount: float = 0.0
    reason: RefundReason = RefundReason.REQUESTED_BY_CUSTOMER
    reason_description: Optional[str] = None
    status: RefundStatus = RefundStatus.PENDING
    gateway_refund_id: Optional[str] = None
    gateway_response: Optional[dict] = None
    created_by: Optional[str] = None
    created_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'payment_id': self.payment_id,
            'amount': self.amount,
            'reason': self.reason.value,
            'reason_description': self.reason_description,
            'status': self.status.value,
            'gateway_refund_id': self.gateway_refund_id,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }