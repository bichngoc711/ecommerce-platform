 
#!/usr/bin/env python
"""
Train embeddings for semantic search and chat
"""
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def generate_sample_products():
    """Generate sample product data"""
    products = []
    
    sample_products = [
        {"name": "iPhone 15 Pro", "description": "Latest Apple smartphone with A17 Pro chip", "category": "Smartphones", "brand": "Apple", "price": 999},
        {"name": "Samsung Galaxy S24", "description": "Flagship Android phone with AI features", "category": "Smartphones", "brand": "Samsung", "price": 899},
        {"name": "MacBook Pro 14", "description": "Professional laptop with M3 chip", "category": "Laptops", "brand": "Apple", "price": 1999},
        {"name": "Nike Air Max", "description": "Comfortable running shoes", "category": "Footwear", "brand": "Nike", "price": 150},
        {"name": "Sony WH-1000XM5", "description": "Noise cancelling headphones", "category": "Audio", "brand": "Sony", "price": 349},
        {"name": "iPad Air", "description": "Lightweight tablet with M1 chip", "category": "Tablets", "brand": "Apple", "price": 599},
        {"name": "Dell XPS 13", "description": "Premium ultrabook laptop", "category": "Laptops", "brand": "Dell", "price": 1299},
        {"name": "Adidas Ultraboost", "description": "Responsive running shoes", "category": "Footwear", "brand": "Adidas", "price": 180},
    ]
    
    for i, p in enumerate(sample_products):
        product = {
            'id': f"prod_{i:03d}",
            'name': p['name'],
            'description': p['description'],
            'category': p['category'],
            'brand': p['brand'],
            'price': p['price']
        }
        products.append(product)
    
    return products

def build_semantic_index():
    """Build semantic search index"""
    print("Building semantic search index...")
    
    products = generate_sample_products()
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    texts = []
    product_ids = []
    
    for p in products:
        text = f"{p['name']} {p['description']} {p['category']} {p['brand']}"
        texts.append(text)
        product_ids.append(p['id'])
    
    embeddings = model.encode(texts)
    
    # Normalize for cosine similarity
    faiss.normalize_L2(embeddings)
    
    # Build index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)
    
    # Save
    index_path = os.path.join(os.path.dirname(__file__), '../models/trained_models/semantic_index.faiss')
    meta_path = os.path.join(os.path.dirname(__file__), '../models/trained_models/semantic_meta.json')
    
    faiss.write_index(index, index_path)
    with open(meta_path, 'w') as f:
        json.dump({
            'product_ids': product_ids,
            'product_texts': texts
        }, f)
    
    print(f"Semantic index saved with {len(products)} products")

def build_chat_index():
    """Build chat knowledge base index"""
    print("Building chat knowledge base index...")
    
    products = generate_sample_products()
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    documents = []
    
    # Add product documents
    for p in products:
        doc = {
            'type': 'product',
            'product_id': p['id'],
            'name': p['name'],
            'price': p['price'],
            'text': f"Product: {p['name']}\nPrice: ${p['price']}\nCategory: {p['category']}\nBrand: {p['brand']}\nDescription: {p['description']}"
        }
        documents.append(doc)
    
    # Add FAQ documents
    faq_path = os.path.join(os.path.dirname(__file__), '../data/faqs.json')
    if os.path.exists(faq_path):
        with open(faq_path, 'r') as f:
            faqs = json.load(f)
            for faq in faqs:
                doc = {
                    'type': 'faq',
                    'question': faq['question'],
                    'answer': faq['answer'],
                    'text': f"Q: {faq['question']}\nA: {faq['answer']}"
                }
                documents.append(doc)
    
    texts = [doc['text'] for doc in documents]
    embeddings = model.encode(texts)
    
    faiss.normalize_L2(embeddings)
    
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)
    
    index_path = os.path.join(os.path.dirname(__file__), '../models/trained_models/chat_index.faiss')
    docs_path = os.path.join(os.path.dirname(__file__), '../models/trained_models/chat_docs.json')
    
    faiss.write_index(index, index_path)
    with open(docs_path, 'w') as f:
        json.dump(documents, f)
    
    print(f"Chat index saved with {len(documents)} documents")

def main():
    print("=" * 50)
    print("Training Embeddings")
    print("=" * 50)
    
    build_semantic_index()
    build_chat_index()
    
    print("\nAll embeddings built successfully!")

if __name__ == '__main__':
    main()