 
from abc import ABC, abstractmethod
from typing import Optional, List
from ..entities.product import Product
from ..entities.category import Category
from ..entities.brand import Brand
from ..entities.variant import Variant

class ProductRepository(ABC):
    
    @abstractmethod
    def save(self, product: Product) -> Product:
        pass
    
    @abstractmethod
    def find_by_id(self, product_id: str) -> Optional[Product]:
        pass
    
    @abstractmethod
    def find_by_slug(self, slug: str) -> Optional[Product]:
        pass
    
    @abstractmethod
    def find_by_sku(self, sku: str) -> Optional[Product]:
        pass
    
    @abstractmethod
    def find_all(self, filters: dict = None, skip: int = 0, limit: int = 20) -> List[Product]:
        pass
    
    @abstractmethod
    def delete(self, product_id: str) -> bool:
        pass
    
    @abstractmethod
    def count(self, filters: dict = None) -> int:
        pass