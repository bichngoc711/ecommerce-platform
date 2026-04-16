 
from typing import Optional, List, Dict
from django.db import transaction
from ...domain.entities.product import Product, ProductStatus
from ...domain.entities.variant import Variant
from ...domain.repositories.product_repository import ProductRepository
from ..models.product_model import ProductModel
from ..models.variant_model import VariantModel
from ..models.category_model import CategoryModel
from ..models.brand_model import BrandModel
from ..querysets.product_queryset import ProductQuerySet
import uuid

class ProductRepositoryImpl(ProductRepository):
    
    def __init__(self):
        self.queryset = ProductQuerySet(ProductModel)
    
    def save(self, product: Product) -> Product:
        """Save product entity"""
        with transaction.atomic():
            model = self._to_model(product)
            model.save()
            
            # Save variants
            for variant in product.variants:
                variant_model = self._variant_to_model(variant, model)
                variant_model.save()
            
            return self._to_entity(model)
    
    def find_by_id(self, product_id: str) -> Optional[Product]:
        """Find product by ID"""
        try:
            model = ProductModel.objects.with_related().get(id=product_id)
            return self._to_entity(model)
        except ProductModel.DoesNotExist:
            return None
    
    def find_by_slug(self, slug: str) -> Optional[Product]:
        """Find product by slug"""
        try:
            model = ProductModel.objects.with_related().get(slug=slug)
            return self._to_entity(model)
        except ProductModel.DoesNotExist:
            return None
    
    def find_by_sku(self, sku: str) -> Optional[Product]:
        """Find product by SKU"""
        try:
            model = ProductModel.objects.with_related().get(sku=sku)
            return self._to_entity(model)
        except ProductModel.DoesNotExist:
            return None
    
    def find_all(self, filters: dict = None, skip: int = 0, limit: int = 20) -> List[Product]:
        """Find all products with filters"""
        qs = ProductModel.objects.with_related().filter(status=ProductStatus.ACTIVE.value)
        
        if filters:
            if 'category_id' in filters:
                qs = qs.by_category(filters['category_id'])
            if 'brand_id' in filters:
                qs = qs.by_brand(filters['brand_id'])
            if 'min_price' in filters or 'max_price' in filters:
                qs = qs.price_range(filters.get('min_price'), filters.get('max_price'))
            if filters.get('in_stock'):
                qs = qs.in_stock()
        
        models = qs[skip:skip+limit]
        return [self._to_entity(m) for m in models]
    
    def delete(self, product_id: str) -> bool:
        """Delete product"""
        try:
            model = ProductModel.objects.get(id=product_id)
            model.delete()
            return True
        except ProductModel.DoesNotExist:
            return False
    
    def count(self, filters: dict = None) -> int:
        """Count products with filters"""
        qs = ProductModel.objects.filter(status=ProductStatus.ACTIVE.value)
        
        if filters:
            if 'category_id' in filters:
                qs = qs.filter(category_id=filters['category_id'])
            if 'brand_id' in filters:
                qs = qs.filter(brand_id=filters['brand_id'])
        
        return qs.count()
    
    def _to_entity(self, model: ProductModel) -> Product:
        """Convert model to domain entity"""
        variants = []
        for v in model.variants.all():
            variant = Variant(
                id=str(v.id),
                product_id=str(model.id),
                sku=v.sku,
                name=v.name,
                attributes=v.attributes,
                price=float(v.price),
                compare_at_price=float(v.compare_at_price) if v.compare_at_price else None,
                cost_price=float(v.cost_price) if v.cost_price else None,
                inventory_quantity=v.inventory_quantity,
                images=v.images,
                weight=float(v.weight) if v.weight else None,
                dimensions=v.dimensions,
                is_active=v.is_active,
                created_at=v.created_at,
                updated_at=v.updated_at
            )
            variants.append(variant)
        
        return Product(
            id=str(model.id),
            sku=model.sku,
            name=model.name,
            slug=model.slug,
            description=model.description,
            short_description=model.short_description,
            category_id=str(model.category_id) if model.category_id else None,
            brand_id=str(model.brand_id) if model.brand_id else None,
            product_type_id=str(model.product_type_id) if model.product_type_id else None,
            price=float(model.price),
            compare_at_price=float(model.compare_at_price) if model.compare_at_price else None,
            cost_price=float(model.cost_price) if model.cost_price else None,
            status=ProductStatus(model.status),
            attributes=model.attributes,
            specifications=model.specifications,
            images=model.images,
            videos=model.videos,
            seo_title=model.seo_title,
            seo_description=model.seo_description,
            seo_keywords=model.seo_keywords,
            weight=float(model.weight) if model.weight else None,
            dimensions=model.dimensions,
            variants=variants,
            inventory_quantity=model.inventory_quantity,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    def _to_model(self, entity: Product) -> ProductModel:
        """Convert domain entity to model"""
        try:
            model = ProductModel.objects.get(id=entity.id) if entity.id else ProductModel()
        except ProductModel.DoesNotExist:
            model = ProductModel()
        
        model.id = entity.id or str(uuid.uuid4())
        model.sku = entity.sku
        model.name = entity.name
        model.description = entity.description
        model.short_description = entity.short_description
        model.price = entity.price
        model.compare_at_price = entity.compare_at_price
        model.cost_price = entity.cost_price
        model.status = entity.status.value
        model.attributes = entity.attributes
        model.specifications = entity.specifications
        model.images = entity.images
        model.videos = entity.videos
        model.seo_title = entity.seo_title
        model.seo_description = entity.seo_description
        model.seo_keywords = entity.seo_keywords
        model.weight = entity.weight
        model.dimensions = entity.dimensions
        model.inventory_quantity = entity.inventory_quantity
        
        if entity.category_id:
            model.category = CategoryModel.objects.get(id=entity.category_id)
        if entity.brand_id:
            model.brand = BrandModel.objects.get(id=entity.brand_id)
        
        return model
    
    def _variant_to_model(self, entity: Variant, product: ProductModel) -> VariantModel:
        """Convert variant entity to model"""
        try:
            model = VariantModel.objects.get(id=entity.id) if entity.id else VariantModel()
        except VariantModel.DoesNotExist:
            model = VariantModel()
        
        model.id = entity.id or str(uuid.uuid4())
        model.product = product
        model.sku = entity.sku
        model.name = entity.name
        model.attributes = entity.attributes
        model.price = entity.price
        model.compare_at_price = entity.compare_at_price
        model.cost_price = entity.cost_price
        model.inventory_quantity = entity.inventory_quantity
        model.images = entity.images
        model.weight = entity.weight
        model.dimensions = entity.dimensions
        model.is_active = entity.is_active
        
        return model