from django.urls import path
from .views.product_view import (
    ProductListView, ProductDetailView, ProductSearchView,
    ProductByCategoryView, ProductByBrandView
)
from .views.category_view import (
    CategoryListView, CategoryDetailView, CategoryTreeView
)

urlpatterns = [
    # SEARCH phải đặt TRƯỚC detail
    path('products/search/', ProductSearchView.as_view(), name='product-search'),
    path('products/category/<str:category_slug>/', ProductByCategoryView.as_view(), name='product-by-category'),
    path('products/brand/<str:brand_slug>/', ProductByBrandView.as_view(), name='product-by-brand'),
    path('products/', ProductListView.as_view(), name='product-list'),
    path('products/<str:pk>/', ProductDetailView.as_view(), name='product-detail'),
    
    # Categories
    path('categories/', CategoryListView.as_view(), name='category-list'),
    path('categories/tree/', CategoryTreeView.as_view(), name='category-tree'),
    path('categories/<str:slug>/', CategoryDetailView.as_view(), name='category-detail'),
]