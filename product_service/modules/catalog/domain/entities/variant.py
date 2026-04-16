 
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, List
import uuid

@dataclass
class Variant:
    id: Optional[str] = None
    product_id: str = ""
    sku: str = ""
    name: str = ""
    attributes: Dict[str, Any] = field(default_factory=dict)
    price: float = 0.0
    compare_at_price: Optional[float] = None
    cost_price: Optional[float] = None
    inventory_quantity: int = 0
    images: List[str] = field(default_factory=list)
    weight: Optional[float] = None
    dimensions: Optional[Dict[str, float]] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.sku and self.product_id:
            import hashlib
            attr_str = str(sorted(self.attributes.items()))
            hash_val = hashlib.md5(f"{self.product_id}{attr_str}".encode()).hexdigest()[:8]
            self.sku = f"VAR-{hash_val.upper()}"
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'product_id': self.product_id,
            'sku': self.sku,
            'name': self.name,
            'attributes': self.attributes,
            'price': self.price,
            'compare_at_price': self.compare_at_price,
            'cost_price': self.cost_price,
            'inventory_quantity': self.inventory_quantity,
            'images': self.images,
            'weight': self.weight,
            'dimensions': self.dimensions,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def is_in_stock(self) -> bool:
        return self.inventory_quantity > 0
    
    def get_discount_percentage(self) -> Optional[float]:
        if self.compare_at_price and self.compare_at_price > self.price:
            return round((self.compare_at_price - self.price) / self.compare_at_price * 100, 2)
        return None