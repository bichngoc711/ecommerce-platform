 
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

class DiscountType(Enum):
    PERCENTAGE = "percentage"
    FIXED = "fixed"

@dataclass
class Coupon:
    code: str
    discount_type: DiscountType
    discount_value: float
    min_order_amount: float = 0.0
    max_discount_amount: Optional[float] = None
    valid_from: datetime = None
    valid_until: datetime = None
    usage_limit: Optional[int] = None
    used_count: int = 0
    is_active: bool = True
    
    def to_dict(self) -> dict:
        return {
            'code': self.code,
            'discount_type': self.discount_type.value,
            'discount_value': self.discount_value,
            'min_order_amount': self.min_order_amount,
            'max_discount_amount': self.max_discount_amount,
            'valid_from': self.valid_from.isoformat() if self.valid_from else None,
            'valid_until': self.valid_until.isoformat() if self.valid_until else None,
            'usage_limit': self.usage_limit,
            'used_count': self.used_count,
            'is_active': self.is_active
        }
    
    def is_valid(self, order_amount: float = 0.0) -> tuple:
        """Check if coupon is valid"""
        if not self.is_active:
            return False, "Coupon is not active"
        
        now = datetime.now()
        if self.valid_from and now < self.valid_from:
            return False, "Coupon not yet valid"
        
        if self.valid_until and now > self.valid_until:
            return False, "Coupon has expired"
        
        if self.usage_limit and self.used_count >= self.usage_limit:
            return False, "Coupon usage limit reached"
        
        if order_amount < self.min_order_amount:
            return False, f"Minimum order amount of ${self.min_order_amount} required"
        
        return True, "Valid"
    
    def calculate_discount(self, order_amount: float) -> float:
        """Calculate discount amount"""
        if self.discount_type == DiscountType.PERCENTAGE:
            discount = order_amount * (self.discount_value / 100)
            if self.max_discount_amount:
                discount = min(discount, self.max_discount_amount)
        else:
            discount = self.discount_value
        
        return min(discount, order_amount)