 
from django.db import models
from django.db.models import Q, QuerySet
from typing import Optional

class ProductQuerySet(models.QuerySet):
    
    def active(self):
        """Filter active products"""
        return self.filter(status='active')
    
    def in_stock(self):
        """Filter products in stock"""
        return self.filter(
            Q(inventory_quantity__gt=0) | Q(variants__inventory_quantity__gt=0)
        ).distinct()
    
    def by_category(self, category_id: str):
        """Filter by category (including subcategories)"""
        from ..models.category_model import CategoryModel
        
        try:
            category = CategoryModel.objects.get(id=category_id)
            subcategories = CategoryModel.objects.filter(path__startswith=category.path)
            return self.filter(category__in=[category] + list(subcategories))
        except CategoryModel.DoesNotExist:
            return self.none()
    
    def by_brand(self, brand_id: str):
        """Filter by brand"""
        return self.filter(brand_id=brand_id)
    
    def price_range(self, min_price: Optional[float] = None, max_price: Optional[float] = None):
        """Filter by price range"""
        qs = self
        if min_price is not None:
            qs = qs.filter(price__gte=min_price)
        if max_price is not None:
            qs = qs.filter(price__lte=max_price)
        return qs
    
    def search(self, query: str):
        """Search products by text"""
        return self.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(sku__icontains=query) |
            Q(category__name__icontains=query) |
            Q(brand__name__icontains=query)
        ).distinct()
    
    def on_sale(self):
        """Filter products on sale"""
        return self.filter(compare_at_price__isnull=False, compare_at_price__gt=models.F('price'))
    
    def with_variants(self):
        """Prefetch variants"""
        return self.prefetch_related('variants')
    
    def with_related(self):
        """Prefetch all related data"""
        return self.select_related('category', 'brand', 'product_type').prefetch_related('variants')