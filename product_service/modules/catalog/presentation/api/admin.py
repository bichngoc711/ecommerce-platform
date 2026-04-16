 
from django.contrib import admin
from django.utils.html import format_html
from ...infrastructure.models import (
    ProductModel, CategoryModel, VariantModel, 
    BrandModel, ProductTypeModel
)

@admin.register(CategoryModel)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'parent', 'level', 'is_active', 'display_order', 'product_count']
    list_filter = ['is_active', 'level']
    search_fields = ['name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['display_order', 'name']
    readonly_fields = ['level', 'path', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'parent')
        }),
        ('Display', {
            'fields': ('image_url', 'is_active', 'display_order')
        }),
        ('SEO', {
            'fields': ('seo_title', 'seo_description'),
            'classes': ('collapse',)
        }),
        ('System', {
            'fields': ('level', 'path', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Products'

@admin.register(BrandModel)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'display_order', 'product_count']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    ordering = ['display_order', 'name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description')
        }),
        ('Media', {
            'fields': ('logo_url', 'website')
        }),
        ('Display', {
            'fields': ('is_active', 'display_order')
        }),
        ('SEO', {
            'fields': ('seo_title', 'seo_description'),
            'classes': ('collapse',)
        }),
        ('System', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Products'

@admin.register(ProductTypeModel)
class ProductTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description')
        }),
        ('Attributes Schema', {
            'fields': ('attributes_schema',),
            'description': 'Define product attributes as JSON schema'
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('System', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

class VariantInline(admin.TabularInline):
    model = VariantModel
    extra = 1
    fields = ['sku', 'name', 'price', 'inventory_quantity', 'is_active']
    readonly_fields = ['created_at', 'updated_at']
    show_change_link = True

@admin.register(ProductModel)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['sku', 'name', 'category', 'brand', 'price', 'status', 'inventory_quantity', 'image_preview']
    list_filter = ['status', 'category', 'brand', 'created_at']
    search_fields = ['sku', 'name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at', 'inventory_quantity']
    inlines = [VariantInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('sku', 'name', 'slug', 'description', 'short_description')
        }),
        ('Categorization', {
            'fields': ('category', 'brand', 'product_type')
        }),
        ('Pricing', {
            'fields': ('price', 'compare_at_price', 'cost_price')
        }),
        ('Inventory', {
            'fields': ('inventory_quantity', 'status')
        }),
        ('Attributes', {
            'fields': ('attributes', 'specifications'),
            'classes': ('wide',)
        }),
        ('Media', {
            'fields': ('images', 'videos'),
        }),
        ('Dimensions', {
            'fields': ('weight', 'dimensions'),
        }),
        ('SEO', {
            'fields': ('seo_title', 'seo_description', 'seo_keywords'),
            'classes': ('collapse',)
        }),
        ('System', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def image_preview(self, obj):
        if obj.images and len(obj.images) > 0:
            return format_html('<img src="{}" width="50" height="50" />', obj.images[0])
        return '-'
    image_preview.short_description = 'Image'
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Update inventory from variants
        obj.inventory_quantity = sum(v.inventory_quantity for v in obj.variants.all())
        obj.save()

@admin.register(VariantModel)
class VariantAdmin(admin.ModelAdmin):
    list_display = ['sku', 'name', 'product', 'price', 'inventory_quantity', 'is_active']
    list_filter = ['is_active', 'product__category', 'created_at']
    search_fields = ['sku', 'name', 'product__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('product', 'sku', 'name')
        }),
        ('Pricing', {
            'fields': ('price', 'compare_at_price', 'cost_price')
        }),
        ('Inventory', {
            'fields': ('inventory_quantity', 'is_active')
        }),
        ('Attributes', {
            'fields': ('attributes',)
        }),
        ('Media', {
            'fields': ('images',)
        }),
        ('Dimensions', {
            'fields': ('weight', 'dimensions'),
        }),
        ('System', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )