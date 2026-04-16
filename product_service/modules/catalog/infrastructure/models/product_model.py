from django.db import models
from django.utils.text import slugify
import uuid
import enum

class ProductStatusEnum(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"

class ProductModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sku = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField(max_length=255, unique=True, db_index=True, blank=True)
    description = models.TextField(blank=True)
    short_description = models.CharField(max_length=500, blank=True)
    category = models.ForeignKey('CategoryModel', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    brand = models.ForeignKey('BrandModel', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    product_type = models.ForeignKey('ProductTypeModel', on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    compare_at_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(
        max_length=20, 
        choices=[(s.value, s.name) for s in ProductStatusEnum], 
        default=ProductStatusEnum.DRAFT.value
    )
    attributes = models.JSONField(default=dict, blank=True)
    specifications = models.JSONField(default=dict, blank=True)
    images = models.JSONField(default=list, blank=True)
    videos = models.JSONField(default=list, blank=True)
    seo_title = models.CharField(max_length=255, blank=True, null=True)
    seo_description = models.TextField(blank=True, null=True)
    seo_keywords = models.CharField(max_length=255, blank=True, null=True)
    weight = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    dimensions = models.JSONField(null=True, blank=True)
    inventory_quantity = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['sku']),
            models.Index(fields=['slug']),
            models.Index(fields=['status']),
            models.Index(fields=['category']),
            models.Index(fields=['brand']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def to_dict(self):
        return {
            'id': str(self.id),
            'sku': self.sku,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'short_description': self.short_description,
            'category_id': str(self.category_id) if self.category_id else None,
            'brand_id': str(self.brand_id) if self.brand_id else None,
            'product_type_id': str(self.product_type_id) if self.product_type_id else None,
            'price': float(self.price),
            'compare_at_price': float(self.compare_at_price) if self.compare_at_price else None,
            'cost_price': float(self.cost_price) if self.cost_price else None,
            'status': self.status,
            'attributes': self.attributes,
            'specifications': self.specifications,
            'images': self.images,
            'videos': self.videos,
            'seo_title': self.seo_title,
            'seo_description': self.seo_description,
            'seo_keywords': self.seo_keywords,
            'weight': float(self.weight) if self.weight else None,
            'dimensions': self.dimensions,
            'variants': [v.to_dict() for v in self.variants.all()],
            'inventory_quantity': self.inventory_quantity,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }