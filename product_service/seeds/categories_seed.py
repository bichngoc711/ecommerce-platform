import os
import sys
import django

# Thêm đường dẫn gốc vào sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.dev')
django.setup()

from modules.catalog.infrastructure.models import CategoryModel

def seed_categories():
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
        print(f"{'Created' if created else 'Exists'}: {cat.name}")
    
    # Create subcategories
    try:
        electronics = CategoryModel.objects.get(name='Electronics')
        subcategories = [
            {'name': 'Smartphones', 'parent': electronics},
            {'name': 'Laptops', 'parent': electronics},
            {'name': 'Tablets', 'parent': electronics},
            {'name': 'Audio', 'parent': electronics},
            {'name': 'Cameras', 'parent': electronics},
        ]
        
        for sub_data in subcategories:
            sub, created = CategoryModel.objects.get_or_create(
                name=sub_data['name'],
                parent=sub_data['parent']
            )
            print(f"{'Created' if created else 'Exists'}: {sub.name} (parent: {electronics.name})")
    except CategoryModel.DoesNotExist:
        print("Electronics category not found, skipping subcategories")
    
    try:
        fashion = CategoryModel.objects.get(name='Fashion')
        fashion_subs = [
            {'name': 'Men', 'parent': fashion},
            {'name': 'Women', 'parent': fashion},
            {'name': 'Kids', 'parent': fashion},
            {'name': 'Shoes', 'parent': fashion},
            {'name': 'Accessories', 'parent': fashion},
        ]
        
        for sub_data in fashion_subs:
            sub, created = CategoryModel.objects.get_or_create(
                name=sub_data['name'],
                parent=sub_data['parent']
            )
            print(f"{'Created' if created else 'Exists'}: {sub.name} (parent: {fashion.name})")
    except CategoryModel.DoesNotExist:
        print("Fashion category not found, skipping subcategories")
    
    print(f"\nTotal categories: {CategoryModel.objects.count()}")

if __name__ == '__main__':
    seed_categories()