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

def add_more_products():
    # Lấy categories
    smartphones = CategoryModel.objects.get(slug='smartphones')
    laptops = CategoryModel.objects.get(slug='laptops')
    audio = CategoryModel.objects.get(slug='audio')
    men = CategoryModel.objects.get(slug='men')
    women = CategoryModel.objects.get(slug='women')
    tablets = CategoryModel.objects.get(slug='tablets')
    
    # Lấy brands
    apple = BrandModel.objects.get(name='Apple')
    samsung = BrandModel.objects.get(name='Samsung')
    sony = BrandModel.objects.get(name='Sony')
    nike = BrandModel.objects.get(name='Nike')
    adidas = BrandModel.objects.get(name='Adidas')
    dell = BrandModel.objects.get(name='Dell')
    hp = BrandModel.objects.get(name='HP')
    lg = BrandModel.objects.get(name='LG')
    microsoft = BrandModel.objects.get(name='Microsoft')
    
    # Lấy product types
    phone_type = ProductTypeModel.objects.get(name='Smartphone')
    laptop_type = ProductTypeModel.objects.get(name='Laptop')
    clothing_type = ProductTypeModel.objects.get(name='Clothing')
    audio_type = ProductTypeModel.objects.get_or_create(name='Audio', defaults={'description': 'Audio'})[0]
    tablet_type = ProductTypeModel.objects.get(name='Tablet')
    
    # Danh sách 20 sản phẩm mới
    new_products = [
        # Smartphones
        ('IPHONE-13', 'iPhone 13', smartphones, apple, phone_type, 599, 45),
        ('IPHONE-12', 'iPhone 12', smartphones, apple, phone_type, 499, 30),
        ('SAMSUNG-A54', 'Samsung Galaxy A54', smartphones, samsung, phone_type, 449, 50),
        ('SAMSUNG-Z-FLIP5', 'Samsung Z Flip 5', smartphones, samsung, phone_type, 999, 25),
        ('XIAOMI-13', 'Xiaomi 13 Pro', smartphones, BrandModel.objects.get_or_create(name='Xiaomi')[0], phone_type, 799, 35),
        
        # Laptops
        ('MACBOOK-AIR', 'MacBook Air M2', laptops, apple, laptop_type, 1199, 20),
        ('DELL-INSPIRON', 'Dell Inspiron 15', laptops, dell, laptop_type, 899, 25),
        ('HP-PAVILION', 'HP Pavilion 14', laptops, hp, laptop_type, 799, 30),
        ('LG-GRAM', 'LG Gram 16', laptops, lg, laptop_type, 1299, 15),
        ('SURFACE-LAPTOP', 'Microsoft Surface Laptop 5', laptops, microsoft, laptop_type, 1099, 18),
        
        # Audio
        ('AIRPODS-PRO', 'Apple AirPods Pro 2', audio, apple, audio_type, 249, 60),
        ('AIRPODS-MAX', 'Apple AirPods Max', audio, apple, audio_type, 549, 20),
        ('JBL-FLIP6', 'JBL Flip 6', audio, BrandModel.objects.get_or_create(name='JBL')[0], audio_type, 129, 70),
        ('BOSE-QC45', 'Bose QuietComfort 45', audio, BrandModel.objects.get_or_create(name='Bose')[0], audio_type, 329, 25),
        
        # Clothing - Men
        ('NIKE-HOODIE', 'Nike Sportswear Hoodie', men, nike, clothing_type, 65, 40),
        ('ADIDAS-JACKET', 'Adidas Track Jacket', men, adidas, clothing_type, 85, 35),
        
        # Clothing - Women
        ('NIKE-SPORTS-BRA', 'Nike Sports Bra', women, nike, clothing_type, 35, 50),
        ('ADIDAS-DRESS', 'Adidas Tennis Dress', women, adidas, clothing_type, 75, 30),
        
        # Tablets
        ('SAMSUNG-TAB-S9', 'Samsung Galaxy Tab S9', tablets, samsung, tablet_type, 799, 25),
        ('LENOVO-TAB', 'Lenovo Tab P12', tablets, BrandModel.objects.get_or_create(name='Lenovo')[0], tablet_type, 399, 30),
    ]
    
    count = 0
    for sku, name, cat, brand, ptype, price, inventory in new_products:
        product, created = ProductModel.objects.get_or_create(
            sku=sku,
            defaults={
                'name': name,
                'description': f'Description for {name}',
                'category': cat,
                'brand': brand,
                'product_type': ptype,
                'price': price,
                'status': ProductStatusEnum.ACTIVE.value,
                'inventory_quantity': inventory,
            }
        )
        if created:
            count += 1
            print(f"Created: {name}")
        else:
            print(f"Exists: {name}")
    
    print(f"\nAdded {count} new products!")
    print(f"Total products: {ProductModel.objects.count()}")

if __name__ == '__main__':
    add_more_products()