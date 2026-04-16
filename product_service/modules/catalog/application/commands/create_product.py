 
from dataclasses import dataclass
from typing import Optional, Dict, Any
from ...services.product_service import ProductService

@dataclass
class CreateProductCommand:
    sku: str
    name: str
    price: float
    description: str = ""
    short_description: str = ""
    category_id: Optional[str] = None
    brand_id: Optional[str] = None
    compare_at_price: Optional[float] = None
    cost_price: Optional[float] = None
    attributes: Dict[str, Any] = None
    specifications: Dict[str, Any] = None
    images: list = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    weight: Optional[float] = None
    dimensions: Optional[Dict] = None

class CreateProductHandler:
    
    def __init__(self):
        self.service = ProductService()
    
    def handle(self, command: CreateProductCommand) -> Optional[Dict]:
        data = {
            'sku': command.sku,
            'name': command.name,
            'price': command.price,
            'description': command.description,
            'short_description': command.short_description,
            'category_id': command.category_id,
            'brand_id': command.brand_id,
            'compare_at_price': command.compare_at_price,
            'cost_price': command.cost_price,
            'attributes': command.attributes or {},
            'specifications': command.specifications or {},
            'images': command.images or [],
            'seo_title': command.seo_title,
            'seo_description': command.seo_description,
            'weight': command.weight,
            'dimensions': command.dimensions
        }
        
        return self.service.create_product(data)