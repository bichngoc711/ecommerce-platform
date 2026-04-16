 
from dataclasses import dataclass, field
from typing import Optional, List, Dict
from ...services.product_service import ProductService

@dataclass
class ListProductsQuery:
    skip: int = 0
    limit: int = 20
    category_id: Optional[str] = None
    brand_id: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    in_stock: bool = False

class ListProductsHandler:
    
    def __init__(self):
        self.service = ProductService()
    
    def handle(self, query: ListProductsQuery) -> List[Dict]:
        filters = {}
        
        if query.category_id:
            filters['category_id'] = query.category_id
        if query.brand_id:
            filters['brand_id'] = query.brand_id
        if query.min_price is not None:
            filters['min_price'] = query.min_price
        if query.max_price is not None:
            filters['max_price'] = query.max_price
        
        return self.service.list_products(filters, query.skip, query.limit)