 
from enum import Enum

class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    FAILED = "failed"
    
    @classmethod
    def can_transition(cls, from_status: 'OrderStatus', to_status: 'OrderStatus') -> bool:
        """Check if status transition is valid"""
        transitions = {
            cls.PENDING: [cls.CONFIRMED, cls.CANCELLED, cls.FAILED],
            cls.CONFIRMED: [cls.PROCESSING, cls.CANCELLED],
            cls.PROCESSING: [cls.SHIPPED, cls.CANCELLED],
            cls.SHIPPED: [cls.DELIVERED, cls.CANCELLED],
            cls.DELIVERED: [cls.REFUNDED],
            cls.CANCELLED: [],
            cls.REFUNDED: [],
            cls.FAILED: [cls.PENDING],
        }
        return to_status in transitions.get(from_status, [])
    
    @classmethod
    def is_final(cls, status: 'OrderStatus') -> bool:
        """Check if status is final (no further transitions)"""
        return status in [cls.DELIVERED, cls.CANCELLED, cls.REFUNDED]