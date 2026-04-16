from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional
from .cart_item import CartItem

@dataclass
class Cart:
    user_id: str
    items: Dict[str, CartItem] = field(default_factory=dict)
    coupon_code: Optional[str] = None
    discount_amount: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    expires_at: datetime = field(default_factory=lambda: datetime.now().timestamp() + 7*24*60*60)
    
    def to_dict(self) -> dict:
        return {
            'user_id': self.user_id,
            'items': {k: v.to_dict() for k, v in self.items.items()},
            'coupon_code': self.coupon_code,
            'discount_amount': self.discount_amount,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if isinstance(self.expires_at, datetime) else self.expires_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Cart':
        items = {}
        for key, item_data in data.get('items', {}).items():
            items[key] = CartItem.from_dict(item_data)
        
        return cls(
            user_id=data['user_id'],
            items=items,
            coupon_code=data.get('coupon_code'),
            discount_amount=data.get('discount_amount', 0.0),
            created_at=datetime.fromisoformat(data['created_at']) if 'created_at' in data else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if 'updated_at' in data else datetime.now(),
            expires_at=datetime.fromisoformat(data['expires_at']) if 'expires_at' in data else datetime.now()
        )
    
    def get_item_key(self, product_id: str, variant_id: Optional[str] = None) -> str:
        """Generate unique key for cart item"""
        if variant_id:
            return f"{product_id}:{variant_id}"
        return product_id
    
    def add_item(self, item: CartItem) -> bool:
        """Add item to cart or update quantity if exists"""
        key = self.get_item_key(item.product_id, item.variant_id)
        
        if key in self.items:
            self.items[key].increment_quantity(item.quantity)
        else:
            self.items[key] = item
        
        self.updated_at = datetime.now()
        return True
    
    def remove_item(self, product_id: str, variant_id: Optional[str] = None) -> bool:
        """Remove item from cart"""
        key = self.get_item_key(product_id, variant_id)
        
        if key in self.items:
            del self.items[key]
            self.updated_at = datetime.now()
            return True
        return False
    
    def update_item_quantity(self, product_id: str, quantity: int, variant_id: Optional[str] = None) -> bool:
        """Update item quantity"""
        key = self.get_item_key(product_id, variant_id)
        
        if key in self.items:
            if quantity <= 0:
                return self.remove_item(product_id, variant_id)
            
            self.items[key].update_quantity(quantity)
            self.updated_at = datetime.now()
            return True
        return False
    
    def clear(self):
        """Clear all items from cart"""
        self.items.clear()
        self.coupon_code = None
        self.discount_amount = 0.0
        self.updated_at = datetime.now()
    
    def get_total_items(self) -> int:
        """Get total number of items in cart"""
        return sum(item.quantity for item in self.items.values())
    
    def get_subtotal(self) -> float:
        """Get subtotal before discount"""
        return sum(item.total_price for item in self.items.values())
    
    def get_total(self) -> float:
        """Get total after discount"""
        subtotal = self.get_subtotal()
        return max(0, subtotal - self.discount_amount)
    
    def is_empty(self) -> bool:
        """Check if cart is empty"""
        return len(self.items) == 0
    
    def get_items_list(self) -> List[CartItem]:
        """Get items as list"""
        return list(self.items.values())
    
    def apply_coupon(self, coupon_code: str, discount_amount: float) -> bool:
        """Apply coupon to cart"""
        subtotal = self.get_subtotal()
        if discount_amount > subtotal:
            discount_amount = subtotal
        
        self.coupon_code = coupon_code
        self.discount_amount = discount_amount
        self.updated_at = datetime.now()
        return True
    
    def remove_coupon(self):
        """Remove coupon from cart"""
        self.coupon_code = None
        self.discount_amount = 0.0
        self.updated_at = datetime.now() 
