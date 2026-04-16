 
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from ...services.product_service import ProductService

@dataclass
class CreateVariantCommand:
    product_id: str
    name: str
    sku: Optional[str] = None
    price: Optional[float] = None
    compare_at_price: Optional[float] = None
    attributes: Dict[str, Any] = None
    inventory_quantity: int = 0
    images: List[str] = None

class CreateVariantHandler:
    
    def __init__(self):
        self.service = ProductService()
    
    def handle(self, command: CreateVariantCommand) -> Optional[Dict]:
        data = {
            'name': command.name,
            'sku': command.sku,
            'price': command.price,
            'compare_at_price': command.compare_at_price,
            'attributes': command.attributes or {},
            'inventory_quantity': command.inventory_quantity,
            'images': command.images or []
        }
        
        return self.service.create_variant(command.product_id, data)