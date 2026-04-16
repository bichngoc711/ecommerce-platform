 
from typing import Optional, List, Dict
from django.db import transaction
from ...domain.entities.product import Product, ProductStatus
from ...domain.entities.variant import Variant
from ...infrastructure.repositories.product_repository_impl import ProductRepositoryImpl
from ...infrastructure.models.product_model import ProductModel
from ...infrastructure.models.variant_model import VariantModel
from ...infrastructure.models.category_model import CategoryModel
from ...infrastructure.models.brand_model import BrandModel
import uuid

class ProductService:
    
    def __init__(self):
        self.repository = ProductRepositoryImpl()
    
    def create_product(self, data: Dict) -> Optional[Dict]:
        """Create new product"""
        with transaction.atomic():
            # Validate required fields
            required = ['sku', 'name', 'price']
            for field in required:
                if field not in data:
                    return None
            
            # Check SKU uniqueness
            if ProductModel.objects.filter(sku=data['sku']).exists():
                return None
            
            product = ProductModel(
                id=str(uuid.uuid4()),
                sku=data['sku'],
                name=data['name'],
                description=data.get('description', ''),
                short_description=data.get('short_description', ''),
                price=data['price'],
                compare_at_price=data.get('compare_at_price'),
                cost_price=data.get('cost_price'),
                status=data.get('status', ProductStatus.DRAFT.value),
                attributes=data.get('attributes', {}),
                specifications=data.get('specifications', {}),
                images=data.get('images', []),
                seo_title=data.get('seo_title'),
                seo_description=data.get('seo_description'),
                seo_keywords=data.get('seo_keywords'),
                weight=data.get('weight'),
                dimensions=data.get('dimensions')
            )
            
            # Set relationships
            if data.get('category_id'):
                product.category = CategoryModel.objects.filter(id=data['category_id']).first()
            if data.get('brand_id'):
                product.brand = BrandModel.objects.filter(id=data['brand_id']).first()
            
            product.save()
            
            return product.to_dict()
    
    def update_product(self, product_id: str, data: Dict) -> Optional[Dict]:
        """Update product"""
        with transaction.atomic():
            try:
                product = ProductModel.objects.get(id=product_id)
            except ProductModel.DoesNotExist:
                return None
            
            updatable_fields = ['name', 'description', 'short_description', 'price',
                               'compare_at_price', 'cost_price', 'status', 'attributes',
                               'specifications', 'images', 'seo_title', 'seo_description',
                               'seo_keywords', 'weight', 'dimensions']
            
            for field in updatable_fields:
                if field in data:
                    setattr(product, field, data[field])
            
            if 'category_id' in data:
                product.category = CategoryModel.objects.filter(id=data['category_id']).first()
            if 'brand_id' in data:
                product.brand = BrandModel.objects.filter(id=data['brand_id']).first()
            
            product.save()
            return product.to_dict()
    
    def delete_product(self, product_id: str) -> bool:
        """Delete product"""
        try:
            product = ProductModel.objects.get(id=product_id)
            product.delete()
            return True
        except ProductModel.DoesNotExist:
            return False
    
    def get_product(self, product_id: str) -> Optional[Dict]:
        """Get product by ID"""
        try:
            product = ProductModel.objects.prefetch_related('variants').get(id=product_id)
            return product.to_dict()
        except ProductModel.DoesNotExist:
            return None
    
    def get_product_by_slug(self, slug: str) -> Optional[Dict]:
        """Get product by slug"""
        try:
            product = ProductModel.objects.prefetch_related('variants').get(slug=slug)
            return product.to_dict()
        except ProductModel.DoesNotExist:
            return None
    
    def list_products(self, filters: Dict = None, skip: int = 0, limit: int = 20) -> List[Dict]:
        """List products with filters"""
        queryset = ProductModel.objects.prefetch_related('variants').filter(
            status=ProductStatus.ACTIVE.value
        )
        
        if filters:
            if 'category_id' in filters:
                queryset = queryset.filter(category_id=filters['category_id'])
            if 'brand_id' in filters:
                queryset = queryset.filter(brand_id=filters['brand_id'])
            if 'min_price' in filters:
                queryset = queryset.filter(price__gte=filters['min_price'])
            if 'max_price' in filters:
                queryset = queryset.filter(price__lte=filters['max_price'])
        
        products = queryset[skip:skip+limit]
        return [p.to_dict() for p in products]
    
    def create_variant(self, product_id: str, data: Dict) -> Optional[Dict]:
        """Create product variant"""
        try:
            product = ProductModel.objects.get(id=product_id)
        except ProductModel.DoesNotExist:
            return None
        
        variant = VariantModel(
            id=str(uuid.uuid4()),
            product=product,
            sku=data.get('sku', f"VAR-{product.sku}-{str(uuid.uuid4())[:8]}"),
            name=data['name'],
            attributes=data.get('attributes', {}),
            price=data.get('price', product.price),
            compare_at_price=data.get('compare_at_price'),
            inventory_quantity=data.get('inventory_quantity', 0),
            images=data.get('images', [])
        )
        
        variant.save()
        
        # Update product inventory
        product.inventory_quantity = sum(v.inventory_quantity for v in product.variants.all())
        product.save()
        
        return variant.to_dict()
    
    def update_variant(self, variant_id: str, data: Dict) -> Optional[Dict]:
        """Update variant"""
        try:
            variant = VariantModel.objects.get(id=variant_id)
        except VariantModel.DoesNotExist:
            return None
        
        updatable = ['name', 'attributes', 'price', 'compare_at_price', 
                    'inventory_quantity', 'images', 'is_active']
        
        for field in updatable:
            if field in data:
                setattr(variant, field, data[field])
        
        variant.save()
        
        # Update product inventory
        product = variant.product
        product.inventory_quantity = sum(v.inventory_quantity for v in product.variants.all())
        product.save()
        
        return variant.to_dict()
    
    def delete_variant(self, variant_id: str) -> bool:
        """Delete variant"""
        try:
            variant = VariantModel.objects.get(id=variant_id)
            product = variant.product
            variant.delete()
            
            # Update product inventory
            product.inventory_quantity = sum(v.inventory_quantity for v in product.variants.all())
            product.save()
            
            return True
        except VariantModel.DoesNotExist:
            return False