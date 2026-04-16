 
from dataclasses import dataclass
from typing import Optional, Dict, Any
from ...services.product_service import ProductService

@dataclass
class UpdateProductCommand:
    product_id: str
    name: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    short_description: Optional[str] = None
    category_id: Optional[str] = None
    brand_id: Optional[str] = None
    compare_at_price: Optional[float] = None
    cost_price: Optional[float] = None
    status: Optional[str] = None
    attributes: Optional[Dict[str, Any]] = None
    specifications: Optional[Dict[str, Any]] = None
    images: Optional[list] = None
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    weight: Optional[float] = None
    dimensions: Optional[Dict] = None

class UpdateProductHandler:
    
    def __init__(self):
        self.service = ProductService()
    
    def handle(self, command: UpdateProductCommand) -> Optional[Dict]:
        data = {k: v for k, v in command.__dict__.items() 
                if v is not None and k != 'product_id'}
        
        return self.service.update_product(command.product_id, data)