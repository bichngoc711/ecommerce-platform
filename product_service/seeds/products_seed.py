import os
import sys
import django
import random

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
django.setup()

from modules.catalog.infrastructure.models import (
    ProductModel, CategoryModel, BrandModel, 
    ProductTypeModel, ProductStatusEnum
)

def seed_products():
    # Get or create product types
    phone_type, _ = ProductTypeModel.objects.get_or_create(
        name='Smartphone',
        defaults={'description': 'Mobile phones'}
    )
    
    laptop_type, _ = ProductTypeModel.objects.get_or_create(
        name='Laptop',
        defaults={'description': 'Portable computers'}
    )
    
    clothing_type, _ = ProductTypeModel.objects.get_or_create(
        name='Clothing',
        defaults={'description': 'Apparel and clothing'}
    )
    
    # Get categories
    try:
        smartphones_cat = CategoryModel.objects.get(slug='smartphones')
        laptops_cat = CategoryModel.objects.get(slug='laptops')
        men_cat = CategoryModel.objects.get(slug='men')
        women_cat = CategoryModel.objects.get(slug='women')
        audio_cat = CategoryModel.objects.get_or_create(
            name='Audio', 
            defaults={'description': 'Audio devices', 'slug': 'audio'}
        )[0]
        tablets_cat = CategoryModel.objects.get_or_create(
            name='Tablets',
            defaults={'description': 'Tablet devices', 'slug': 'tablets'}
        )[0]
    except CategoryModel.DoesNotExist:
        print("Categories not found. Run categories_seed.py first!")
        return
    
    # Get brands
    try:
        apple = BrandModel.objects.get(name='Apple')
        samsung = BrandModel.objects.get(name='Samsung')
        nike = BrandModel.objects.get(name='Nike')
        adidas = BrandModel.objects.get(name='Adidas')
        dell = BrandModel.objects.get(name='Dell')
        sony = BrandModel.objects.get_or_create(
            name='Sony',
            defaults={'description': 'Electronics and entertainment'}
        )[0]
    except BrandModel.DoesNotExist:
        print("Brands not found. Run brands_seed.py first!")
        return
    
    # Sample products
    products_data = [
        {
            'sku': 'IPHONE-15-PRO',
            'name': 'iPhone 15 Pro',
            'description': 'The most powerful iPhone ever with A17 Pro chip.',
            'category': smartphones_cat,
            'brand': apple,
            'product_type': phone_type,
            'price': 999.00,
            'inventory': 50,
        },
        {
            'sku': 'SAMSUNG-S24-ULTRA',
            'name': 'Samsung Galaxy S24 Ultra',
            'description': 'Experience the next level of Galaxy AI.',
            'category': smartphones_cat,
            'brand': samsung,
            'product_type': phone_type,
            'price': 1199.00,
            'inventory': 40,
        },
        {
            'sku': 'IPHONE-14',
            'name': 'iPhone 14',
            'description': 'A15 Bionic chip, amazing camera.',
            'category': smartphones_cat,
            'brand': apple,
            'product_type': phone_type,
            'price': 699.00,
            'inventory': 60,
        },
        {
            'sku': 'MACBOOK-PRO-14',
            'name': 'MacBook Pro 14"',
            'description': 'Supercharged by M3 Pro chip.',
            'category': laptops_cat,
            'brand': apple,
            'product_type': laptop_type,
            'price': 1999.00,
            'inventory': 15,
        },
        {
            'sku': 'DELL-XPS-13',
            'name': 'Dell XPS 13',
            'description': 'The ultimate laptop for creators.',
            'category': laptops_cat,
            'brand': dell,
            'product_type': laptop_type,
            'price': 1299.00,
            'inventory': 20,
        },
        {
            'sku': 'NIKE-AIR-MAX',
            'name': 'Nike Air Max 270',
            'description': 'Legendary Air Max cushioning.',
            'category': men_cat,
            'brand': nike,
            'product_type': clothing_type,
            'price': 150.00,
            'inventory': 25,
        },
        {
            'sku': 'ADIDAS-ULTRABOOST',
            'name': 'Adidas Ultraboost 22',
            'description': 'Responsive cushioning and energy return.',
            'category': men_cat,
            'brand': adidas,
            'product_type': clothing_type,
            'price': 180.00,
            'inventory': 20,
        },
        {
            'sku': 'SAMSUNG-GALAXY-BUDS',
            'name': 'Samsung Galaxy Buds 2 Pro',
            'description': 'Hi-Fi sound with intelligent ANC.',
            'category': audio_cat,
            'brand': samsung,
            'product_type': ProductTypeModel.objects.get_or_create(name='Audio', defaults={'description': 'Audio'})[0],
            'price': 199.00,
            'inventory': 45,
        },
        {
            'sku': 'SONY-WH1000XM5',
            'name': 'Sony WH-1000XM5',
            'description': 'Industry-leading noise canceling.',
            'category': audio_cat,
            'brand': sony,
            'product_type': ProductTypeModel.objects.get(name='Audio'),
            'price': 349.00,
            'inventory': 25,
        },
        {
            'sku': 'IPAD-AIR',
            'name': 'iPad Air',
            'description': 'Serious performance in a thin design.',
            'category': tablets_cat,
            'brand': apple,
            'product_type': ProductTypeModel.objects.get_or_create(name='Tablet', defaults={'description': 'Tablet'})[0],
            'price': 599.00,
            'inventory': 30,
        },
        {
            'sku': 'NIKE-DRI-FIT',
            'name': 'Nike Dri-FIT T-Shirt',
            'description': 'Sweat-wicking fabric.',
            'category': women_cat,
            'brand': nike,
            'product_type': clothing_type,
            'price': 35.00,
            'inventory': 50,
        },
        {
            'sku': 'ADIDAS-LEGGINGS',
            'name': 'Adidas Yoga Leggings',
            'description': 'High-waisted leggings.',
            'category': women_cat,
            'brand': adidas,
            'product_type': clothing_type,
            'price': 55.00,
            'inventory': 35,
        },
    ]
    
    for prod_data in products_data:
        product, created = ProductModel.objects.get_or_create(
            sku=prod_data['sku'],
            defaults={
                'name': prod_data['name'],
                'description': prod_data['description'],
                'category': prod_data['category'],
                'brand': prod_data['brand'],
                'product_type': prod_data['product_type'],
                'price': prod_data['price'],
                'status': ProductStatusEnum.ACTIVE.value,
                'inventory_quantity': prod_data['inventory'],
                'images': [f"https://via.placeholder.com/500?text={prod_data['name'].replace(' ', '+')}"],
            }
        )
        print(f"{'Created' if created else 'Exists'}: {product.name} (SKU: {product.sku})")
    
    print(f"\nTotal products: {ProductModel.objects.count()}")

if __name__ == '__main__':
    seed_products()