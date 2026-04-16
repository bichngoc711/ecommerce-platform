 
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any

@dataclass
class CartItem:
    product_id: str
    variant_id: Optional[str]
    name: str
    quantity: int
    unit_price: float
    total_price: float
    image_url: Optional[str] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    added_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> dict:
        return {
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'name': self.name,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'image_url': self.image_url,
            'attributes': self.attributes,
            'added_at': self.added_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CartItem':
        return cls(
            product_id=data['product_id'],
            variant_id=data.get('variant_id'),
            name=data['name'],
            quantity=data['quantity'],
            unit_price=data['unit_price'],
            total_price=data['total_price'],
            image_url=data.get('image_url'),
            attributes=data.get('attributes', {}),
            added_at=datetime.fromisoformat(data['added_at']) if 'added_at' in data else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if 'updated_at' in data else datetime.now()
        )
    
    def update_quantity(self, quantity: int):
        self.quantity = quantity
        self.total_price = self.unit_price * quantity
        self.updated_at = datetime.now()
    
    def increment_quantity(self, amount: int = 1):
        self.quantity += amount
        self.total_price = self.unit_price * self.quantity
        self.updated_at = datetime.now()