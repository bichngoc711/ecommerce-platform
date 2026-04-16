from django.core.management.base import BaseCommand
from modules.catalog.infrastructure.models import CategoryModel

class Command(BaseCommand):
    help = 'Seed categories data'
    
    def handle(self, *args, **options):
        categories_data = [
            {'name': 'Electronics', 'description': 'Electronic devices and accessories'},
            {'name': 'Fashion', 'description': 'Clothing, shoes, and accessories'},
            {'name': 'Home & Living', 'description': 'Furniture and home decor'},
            {'name': 'Books', 'description': 'Books and magazines'},
            {'name': 'Sports', 'description': 'Sports equipment and apparel'},
            {'name': 'Toys', 'description': 'Toys and games for all ages'},
            {'name': 'Beauty', 'description': 'Beauty and personal care products'},
            {'name': 'Automotive', 'description': 'Car parts and accessories'},
            {'name': 'Groceries', 'description': 'Food and beverages'},
            {'name': 'Health', 'description': 'Health and wellness products'},
        ]
        
        for cat_data in categories_data:
            cat, created = CategoryModel.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            self.stdout.write(f"{'Created' if created else 'Exists'}: {cat.name}")
        
        # Subcategories
        try:
            electronics = CategoryModel.objects.get(name='Electronics')
            subs = [
                ('Smartphones', electronics),
                ('Laptops', electronics),
                ('Tablets', electronics),
                ('Audio', electronics),
                ('Cameras', electronics),
            ]
            for name, parent in subs:
                sub, created = CategoryModel.objects.get_or_create(name=name, parent=parent)
                self.stdout.write(f"{'Created' if created else 'Exists'}: {name}")
        except CategoryModel.DoesNotExist:
            pass
        
        try:
            fashion = CategoryModel.objects.get(name='Fashion')
            subs = [
                ('Men', fashion),
                ('Women', fashion),
                ('Kids', fashion),
                ('Shoes', fashion),
                ('Accessories', fashion),
            ]
            for name, parent in subs:
                sub, created = CategoryModel.objects.get_or_create(name=name, parent=parent)
                self.stdout.write(f"{'Created' if created else 'Exists'}: {name}")
        except CategoryModel.DoesNotExist:
            pass
        
        self.stdout.write(self.style.SUCCESS(f'Done! Total categories: {CategoryModel.objects.count()}'))