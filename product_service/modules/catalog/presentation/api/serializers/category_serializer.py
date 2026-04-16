from rest_framework import serializers

class CategorySerializer(serializers.Serializer):
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.SlugField(read_only=True)
    description = serializers.CharField(allow_blank=True, required=False)
    parent_id = serializers.UUIDField(allow_null=True, required=False)
    level = serializers.IntegerField(read_only=True)
    path = serializers.CharField(read_only=True)
    image_url = serializers.URLField(allow_null=True, required=False)
    is_active = serializers.BooleanField(default=True)
    display_order = serializers.IntegerField(default=0)
    seo_title = serializers.CharField(allow_null=True, allow_blank=True, required=False)
    seo_description = serializers.CharField(allow_null=True, allow_blank=True, required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    children = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()
    
    def get_children(self, obj):
        if hasattr(obj, 'children'):
            children = obj.children.filter(is_active=True)
            return CategorySerializer(children, many=True).data
        return []
    
    def get_product_count(self, obj):
        return obj.products.filter(status='active').count()


class BrandSerializer(serializers.Serializer):
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.SlugField(read_only=True)
    description = serializers.CharField(allow_blank=True, required=False)
    logo_url = serializers.URLField(allow_null=True, required=False)
    website = serializers.URLField(allow_null=True, required=False)
    is_active = serializers.BooleanField(default=True)
    display_order = serializers.IntegerField(default=0)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    product_count = serializers.SerializerMethodField()
    
    def get_product_count(self, obj):
        return obj.products.filter(status='active').count()