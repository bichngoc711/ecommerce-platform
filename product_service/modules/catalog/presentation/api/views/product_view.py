from rest_framework import generics, filters
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from ..serializers.product_serializer import ProductSerializer
from ....infrastructure.models.product_model import ProductModel, ProductStatusEnum
from ....infrastructure.models.category_model import CategoryModel

# Đổi từ ListAPIView -> ListCreateAPIView để hỗ trợ POST (Thêm)
class ProductListView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category_id', 'brand_id', 'status']
    search_fields = ['name', 'description', 'sku']
    ordering_fields = ['name', 'price', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = ProductModel.objects.prefetch_related('variants').filter(
            status=ProductStatusEnum.ACTIVE.value
        )
        
        # LỌC THEO CATEGORY
        category_id = self.request.query_params.get('category')
        if category_id:
            try:
                category = CategoryModel.objects.get(id=category_id)
                subcategory_ids = CategoryModel.objects.filter(
                    path__startswith=category.path
                ).values_list('id', flat=True)
                queryset = queryset.filter(category_id__in=subcategory_ids)
            except CategoryModel.DoesNotExist:
                pass
        
        # LỌC THEO GIÁ
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=float(min_price))
        if max_price:
            queryset = queryset.filter(price__lte=float(max_price))
        
        # LỌC THEO BRAND
        brand_id = self.request.query_params.get('brand')
        if brand_id:
            queryset = queryset.filter(brand_id=brand_id)
        
        # TÌM KIẾM
        search_query = self.request.query_params.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query) |
                Q(sku__icontains=search_query)
            ).distinct()
        
        # SẮP XẾP
        ordering = self.request.query_params.get('ordering')
        if ordering:
            queryset = queryset.order_by(ordering)
        
        return queryset

# Đổi từ RetrieveAPIView -> RetrieveUpdateDestroyAPIView để hỗ trợ PUT/PATCH/DELETE
class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer
    lookup_field = 'pk'
    queryset = ProductModel.objects.prefetch_related('variants').all()

class ProductSearchView(generics.ListAPIView):
    serializer_class = ProductSerializer
    
    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        if not query:
            return ProductModel.objects.none()
        
        return ProductModel.objects.prefetch_related('variants').filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(sku__icontains=query) |
            Q(category__name__icontains=query) |
            Q(brand__name__icontains=query),
            status=ProductStatusEnum.ACTIVE.value
        ).distinct()
    
class ProductByCategoryView(generics.ListAPIView):
    serializer_class = ProductSerializer
    
    def get_queryset(self):
        category_slug = self.kwargs.get('category_slug')
        try:
            category = CategoryModel.objects.get(slug=category_slug)
            subcategories = CategoryModel.objects.filter(path__startswith=category.path)
            return ProductModel.objects.prefetch_related('variants').filter(
                Q(category=category) | Q(category__in=subcategories),
                status=ProductStatusEnum.ACTIVE.value
            ).distinct()
        except CategoryModel.DoesNotExist:
            return ProductModel.objects.none()

class ProductByBrandView(generics.ListAPIView):
    serializer_class = ProductSerializer
    
    def get_queryset(self):
        brand_slug = self.kwargs.get('brand_slug')
        return ProductModel.objects.prefetch_related('variants').filter(
            brand__slug=brand_slug,
            status=ProductStatusEnum.ACTIVE.value
        )