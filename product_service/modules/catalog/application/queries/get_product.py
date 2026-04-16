 
from dataclasses import dataclass
from typing import Optional, Dict
from ...services.product_service import ProductService

@dataclass
class GetProductQuery:
    product_id: Optional[str] = None
    slug: Optional[str] = None

class GetProductHandler:
    
    def __init__(self):
        self.service = ProductService()
    
    def handle(self, query: GetProductQuery) -> Optional[Dict]:
        if query.product_id:
            return self.service.get_product(query.product_id)
        elif query.slug:
            return self.service.get_product_by_slug(query.slug)
        return None