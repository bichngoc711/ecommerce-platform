 
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
import uuid

class ProductStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"

@dataclass
class Product:
    id: Optional[str] = None
    sku: str = ""
    name: str = ""
    slug: str = ""
    description: str = ""
    short_description: str = ""
    category_id: Optional[str] = None
    brand_id: Optional[str] = None
    product_type_id: Optional[str] = None
    price: float = 0.0
    compare_at_price: Optional[float] = None
    cost_price: Optional[float] = None
    status: ProductStatus = ProductStatus.DRAFT
    attributes: Dict[str, Any] = field(default_factory=dict)
    specifications: Dict[str, Any] = field(default_factory=dict)
    images: List[str] = field(default_factory=list)
    videos: List[str] = field(default_factory=list)
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    seo_keywords: Optional[str] = None
    weight: Optional[float] = None
    dimensions: Optional[Dict[str, float]] = None
    variants: List['Variant'] = field(default_factory=list)
    inventory_quantity: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.slug and self.name:
            import re
            self.slug = re.sub(r'[^a-z0-9]+', '-', self.name.lower()).strip('-')
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'sku': self.sku,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'short_description': self.short_description,
            'category_id': self.category_id,
            'brand_id': self.brand_id,
            'product_type_id': self.product_type_id,
            'price': self.price,
            'compare_at_price': self.compare_at_price,
            'cost_price': self.cost_price,
            'status': self.status.value,
            'attributes': self.attributes,
            'specifications': self.specifications,
            'images': self.images,
            'videos': self.videos,
            'seo_title': self.seo_title,
            'seo_description': self.seo_description,
            'seo_keywords': self.seo_keywords,
            'weight': self.weight,
            'dimensions': self.dimensions,
            'variants': [v.to_dict() for v in self.variants],
            'inventory_quantity': self.inventory_quantity,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_discount_percentage(self) -> Optional[float]:
        if self.compare_at_price and self.compare_at_price > self.price:
            return round((self.compare_at_price - self.price) / self.compare_at_price * 100, 2)
        return None
    
    def is_on_sale(self) -> bool:
        return self.compare_at_price is not None and self.compare_at_price > self.price
    
    def is_in_stock(self) -> bool:
        return self.inventory_quantity > 0 or any(v.inventory_quantity > 0 for v in self.variants)
    
    def get_min_price(self) -> float:
        if self.variants:
            return min(v.price for v in self.variants)
        return self.price
    
    def get_max_price(self) -> float:
        if self.variants:
            return max(v.price for v in self.variants)
        return self.price