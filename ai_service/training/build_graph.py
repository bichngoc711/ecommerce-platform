 
#!/usr/bin/env python
"""
Build knowledge graph from product data
"""
import os
import sys
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.knowledge_graph.graph_builder import KnowledgeGraphBuilder

def generate_sample_products():
    """Generate sample product data"""
    return [
        {
            'id': 'iphone15',
            'name': 'iPhone 15 Pro',
            'price': 999,
            'category': 'Smartphones',
            'brand': 'Apple',
            'attributes': {'storage': '256GB', 'color': 'Natural Titanium'}
        },
        {
            'id': 's24ultra',
            'name': 'Samsung Galaxy S24 Ultra',
            'price': 1199,
            'category': 'Smartphones',
            'brand': 'Samsung',
            'attributes': {'storage': '512GB', 'color': 'Titanium Gray'}
        },
        {
            'id': 'macbook14',
            'name': 'MacBook Pro 14',
            'price': 1999,
            'category': 'Laptops',
            'brand': 'Apple',
            'attributes': {'cpu': 'M3 Pro', 'ram': '18GB'}
        },
        {
            'id': 'airmax',
            'name': 'Nike Air Max',
            'price': 150,
            'category': 'Footwear',
            'brand': 'Nike',
            'attributes': {'size': '10', 'color': 'Black'}
        },
        {
            'id': 'wh1000xm5',
            'name': 'Sony WH-1000XM5',
            'price': 349,
            'category': 'Audio',
            'brand': 'Sony',
            'attributes': {'color': 'Black', 'wireless': True}
        }
    ]

def main():
    print("=" * 50)
    print("Building Knowledge Graph")
    print("=" * 50)
    
    products = generate_sample_products()
    
    kg_builder = KnowledgeGraphBuilder()
    kg_builder.build_product_graph(products)
    
    print(f"Knowledge graph built with {len(products)} products")
    kg_builder.close()

if __name__ == '__main__':
    main()