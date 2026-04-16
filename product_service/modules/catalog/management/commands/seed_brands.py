from django.core.management.base import BaseCommand
from modules.catalog.infrastructure.models import BrandModel

class Command(BaseCommand):
    help = 'Seed brands data'
    
    def handle(self, *args, **options):
        brands_data = [
            {'name': 'Apple', 'description': 'Premium electronics', 'website': 'https://apple.com'},
            {'name': 'Samsung', 'description': 'Electronics and appliances', 'website': 'https://samsung.com'},
            {'name': 'Sony', 'description': 'Electronics and entertainment', 'website': 'https://sony.com'},
            {'name': 'Nike', 'description': 'Sportswear and equipment', 'website': 'https://nike.com'},
            {'name': 'Adidas', 'description': 'Sportswear and accessories', 'website': 'https://adidas.com'},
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
            self.stdout.write(f"{'Created' if created else 'Exists'}: {brand.name}")
        
        self.stdout.write(self.style.SUCCESS(f'Done! Total brands: {BrandModel.objects.count()}'))