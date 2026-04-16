 
from dataclasses import dataclass, field
from typing import Optional, Dict, Any

@dataclass
class OrderItem:
    id: Optional[str] = None
    order_id: Optional[str] = None
    product_id: str = ""
    variant_id: Optional[str] = None
    name: str = ""
    sku: str = ""
    quantity: int = 1
    unit_price: float = 0.0
    total_price: float = 0.0
    discount_amount: float = 0.0
    attributes: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'name': self.name,
            'sku': self.sku,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'discount_amount': self.discount_amount,
            'attributes': self.attributes
        }