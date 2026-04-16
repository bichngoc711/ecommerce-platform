from rest_framework import serializers
from ....infrastructure.models.product_model import ProductModel
from ....infrastructure.models.variant_model import VariantModel

class VariantSerializer(serializers.ModelSerializer):
    class Meta:
        model = VariantModel
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    variants = VariantSerializer(many=True, read_only=True)
    slug = serializers.SlugField(read_only=True)
    discount_percentage = serializers.SerializerMethodField()
    is_on_sale = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    min_price = serializers.SerializerMethodField()
    max_price = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductModel
        fields = '__all__'
        read_only_fields = ['slug', 'created_at', 'updated_at']  # BỎ inventory_quantity
    
    def get_discount_percentage(self, obj):
        if obj.compare_at_price and obj.compare_at_price > obj.price:
            return round((obj.compare_at_price - obj.price) / obj.compare_at_price * 100, 2)
        return None
    
    def get_is_on_sale(self, obj):
        return obj.compare_at_price is not None and obj.compare_at_price > obj.price
    
    def get_is_in_stock(self, obj):
        return obj.inventory_quantity > 0 or any(v.inventory_quantity > 0 for v in obj.variants.all())
    
    def get_min_price(self, obj):
        variants = obj.variants.all()
        if variants:
            return min(v.price for v in variants)
        return obj.price
    
    def get_max_price(self, obj):
        variants = obj.variants.all()
        if variants:
            return max(v.price for v in variants)
        return obj.price