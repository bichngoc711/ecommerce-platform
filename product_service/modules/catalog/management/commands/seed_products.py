from django.core.management.base import BaseCommand
from modules.catalog.infrastructure.models import (
    ProductModel, CategoryModel, BrandModel, 
    ProductTypeModel, ProductStatusEnum
)

class Command(BaseCommand):
    help = 'Seed products data (>=10 products)'
    
    def handle(self, *args, **options):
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
        audio_type, _ = ProductTypeModel.objects.get_or_create(
            name='Audio',
            defaults={'description': 'Audio devices'}
        )
        tablet_type, _ = ProductTypeModel.objects.get_or_create(
            name='Tablet',
            defaults={'description': 'Tablet devices'}
        )
        
        # Get categories
        try:
            smartphones_cat = CategoryModel.objects.get(slug='smartphones')
            laptops_cat = CategoryModel.objects.get(slug='laptops')
            men_cat = CategoryModel.objects.get(slug='men')
            women_cat = CategoryModel.objects.get(slug='women')
            audio_cat = CategoryModel.objects.get(slug='audio')
            tablets_cat = CategoryModel.objects.get(slug='tablets')
        except CategoryModel.DoesNotExist as e:
            self.stdout.write(self.style.ERROR(f'Category not found: {e}. Run seed_categories first!'))
            return
        
        # Get brands
        try:
            apple = BrandModel.objects.get(name='Apple')
            samsung = BrandModel.objects.get(name='Samsung')
            nike = BrandModel.objects.get(name='Nike')
            adidas = BrandModel.objects.get(name='Adidas')
            dell = BrandModel.objects.get(name='Dell')
            sony = BrandModel.objects.get(name='Sony')
        except BrandModel.DoesNotExist as e:
            self.stdout.write(self.style.ERROR(f'Brand not found: {e}. Run seed_brands first!'))
            return
        
        products_data = [
            {'sku': 'IPHONE-15-PRO', 'name': 'iPhone 15 Pro', 'category': smartphones_cat, 'brand': apple, 'product_type': phone_type, 'price': 999, 'inventory': 50},
            {'sku': 'SAMSUNG-S24-ULTRA', 'name': 'Samsung Galaxy S24 Ultra', 'category': smartphones_cat, 'brand': samsung, 'product_type': phone_type, 'price': 1199, 'inventory': 40},
            {'sku': 'IPHONE-14', 'name': 'iPhone 14', 'category': smartphones_cat, 'brand': apple, 'product_type': phone_type, 'price': 699, 'inventory': 60},
            {'sku': 'MACBOOK-PRO-14', 'name': 'MacBook Pro 14"', 'category': laptops_cat, 'brand': apple, 'product_type': laptop_type, 'price': 1999, 'inventory': 15},
            {'sku': 'DELL-XPS-13', 'name': 'Dell XPS 13', 'category': laptops_cat, 'brand': dell, 'product_type': laptop_type, 'price': 1299, 'inventory': 20},
            {'sku': 'NIKE-AIR-MAX', 'name': 'Nike Air Max 270', 'category': men_cat, 'brand': nike, 'product_type': clothing_type, 'price': 150, 'inventory': 25},
            {'sku': 'ADIDAS-ULTRABOOST', 'name': 'Adidas Ultraboost 22', 'category': men_cat, 'brand': adidas, 'product_type': clothing_type, 'price': 180, 'inventory': 20},
            {'sku': 'SAMSUNG-BUDS2', 'name': 'Samsung Galaxy Buds 2 Pro', 'category': audio_cat, 'brand': samsung, 'product_type': audio_type, 'price': 199, 'inventory': 45},
            {'sku': 'SONY-WH1000XM5', 'name': 'Sony WH-1000XM5', 'category': audio_cat, 'brand': sony, 'product_type': audio_type, 'price': 349, 'inventory': 25},
            {'sku': 'IPAD-AIR', 'name': 'iPad Air', 'category': tablets_cat, 'brand': apple, 'product_type': tablet_type, 'price': 599, 'inventory': 30},
            {'sku': 'NIKE-DRI-FIT', 'name': 'Nike Dri-FIT T-Shirt', 'category': women_cat, 'brand': nike, 'product_type': clothing_type, 'price': 35, 'inventory': 50},
            {'sku': 'ADIDAS-LEGGINGS', 'name': 'Adidas Yoga Leggings', 'category': women_cat, 'brand': adidas, 'product_type': clothing_type, 'price': 55, 'inventory': 35},
        ]
        
        for prod_data in products_data:
            product, created = ProductModel.objects.get_or_create(
                sku=prod_data['sku'],
                defaults={
                    'name': prod_data['name'],
                    'description': f"Description for {prod_data['name']}",
                    'category': prod_data['category'],
                    'brand': prod_data['brand'],
                    'product_type': prod_data['product_type'],
                    'price': prod_data['price'],
                    'status': ProductStatusEnum.ACTIVE.value,
                    'inventory_quantity': prod_data['inventory'],
                }
            )
            self.stdout.write(f"{'Created' if created else 'Exists'}: {product.name}")
        
        self.stdout.write(self.style.SUCCESS(f'Done! Total products: {ProductModel.objects.count()}'))