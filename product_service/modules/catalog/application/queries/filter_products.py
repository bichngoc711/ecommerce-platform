 
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from ...services.product_service import ProductService

@dataclass
class FilterProductsQuery:
    filters: Dict[str, Any] = field(default_factory=dict)
    skip: int = 0
    limit: int = 20
    order_by: str = '-created_at'

class FilterProductsHandler:
    
    def __init__(self):
        self.service = ProductService()
    
    def handle(self, query: FilterProductsQuery) -> List[Dict]:
        return self.service.list_products(query.filters, query.skip, query.limit)