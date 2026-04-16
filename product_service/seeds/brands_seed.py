import os
import sys
import django

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
django.setup()

from modules.catalog.infrastructure.models import BrandModel

def seed_brands():
    brands_data = [
        {'name': 'Apple', 'description': 'Premium electronics', 'website': 'https://apple.com'},
        {'name': 'Samsung', 'description': 'Electronics and appliances', 'website': 'https://samsung.com'},
        {'name': 'Sony', 'description': 'Electronics and entertainment', 'website': 'https://sony.com'},
        {'name': 'Nike', 'description': 'Sportswear and equipment', 'website': 'https://nike.com'},
        {'name': 'Adidas', 'description': 'Sportswear and accessories', 'website': 'https://adidas.com'},
        {'name': 'Zara', 'description': 'Fashion clothing', 'website': 'https://zara.com'},
        {'name': 'H&M', 'description': 'Fashion and accessories', 'website': 'https://hm.com'},
        {'name': 'IKEA', 'description': 'Furniture and home accessories', 'website': 'https://ikea.com'},
        {'name': 'Dell', 'description': 'Computers and electronics', 'website': 'https://dell.com'},
        {'name': 'HP', 'description': 'Computers and printers', 'website': 'https://hp.com'},
        {'name': 'LG', 'description': 'Electronics and appliances', 'website': 'https://lg.com'},
        {'name': 'Microsoft', 'description': 'Software and hardware', 'website': 'https://microsoft.com'},
    ]
    
    for brand_data in brands_data:
        brand, created = BrandModel.objects.get_or_create(
            name=brand_data['name'],
            defaults={
                'description': brand_data['description'],
                'website': brand_data['website']
            }
        )
        print(f"{'Created' if created else 'Exists'}: {brand.name}")
    
    print(f"\nTotal brands: {BrandModel.objects.count()}")

if __name__ == '__main__':
    seed_brands()