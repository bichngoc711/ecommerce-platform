from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

class StockStatus(Enum):
    IN_STOCK = "in_stock"
    LOW_STOCK = "low_stock"
    OUT_OF_STOCK = "out_of_stock"
    PRE_ORDER = "pre_order"
    DISCONTINUED = "discontinued"

@dataclass
class Stock:
    id: Optional[str] = None
    product_id: str = ""
    variant_id: Optional[str] = None
    warehouse_id: str = ""
    sku: str = ""
    quantity: int = 0
    reserved_quantity: int = 0
    reorder_point: int = 10
    reorder_quantity: int = 50
    status: StockStatus = StockStatus.IN_STOCK
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'warehouse_id': self.warehouse_id,
            'sku': self.sku,
            'quantity': self.quantity,
            'reserved_quantity': self.reserved_quantity,
            'available_quantity': self.get_available_quantity(),
            'reorder_point': self.reorder_point,
            'reorder_quantity': self.reorder_quantity,
            'status': self.status.value,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_available_quantity(self) -> int:
        return max(0, self.quantity - self.reserved_quantity)
    
    def can_fulfill(self, quantity: int) -> bool:
        return self.get_available_quantity() >= quantity
    
    def reserve(self, quantity: int) -> bool:
        if not self.can_fulfill(quantity):
            return False
        self.reserved_quantity += quantity
        return True
    
    def release(self, quantity: int) -> bool:
        if quantity > self.reserved_quantity:
            return False
        self.reserved_quantity -= quantity
        return True
    
    def commit(self, quantity: int) -> bool:
        if quantity > self.reserved_quantity:
            return False
        self.quantity -= quantity
        self.reserved_quantity -= quantity
        return True
    
    def needs_reorder(self) -> bool:
        return self.get_available_quantity() <= self.reorder_point