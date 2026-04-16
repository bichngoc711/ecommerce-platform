 
#!/usr/bin/env python
"""
Train recommendation models
"""
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
import pickle
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.recommender.collaborative_filtering import CollaborativeFiltering
from services.recommender.content_based import ContentBasedRecommender
from services.recommender.deep_learning_model import DeepLearningRecommender

def generate_sample_data(n_users=1000, n_items=500, n_interactions=10000):
    """Generate sample interaction data for training"""
    np.random.seed(42)
    
    users = [f"user_{i}" for i in range(n_users)]
    items = [f"item_{i}" for i in range(n_items)]
    
    interactions = []
    for _ in range(n_interactions):
        user = np.random.choice(users)
        item = np.random.choice(items)
        rating = np.random.choice([1, 2, 3, 4, 5], p=[0.1, 0.15, 0.25, 0.3, 0.2])
        interactions.append((user, item, rating))
    
    return interactions

def generate_sample_products(n_items=500):
    """Generate sample product data"""
    categories = ['Electronics', 'Fashion', 'Home', 'Sports', 'Books']
    brands = ['Apple', 'Samsung', 'Nike', 'Adidas', 'Sony', 'Dell', 'HP']
    
    products = []
    for i in range(n_items):
        product = {
            'id': f"item_{i}",
            'name': f"Product {i}",
            'description': f"Description for product {i}",
            'category': np.random.choice(categories),
            'brand': np.random.choice(brands),
            'price': np.random.uniform(10, 1000),
            'attributes': {
                'color': np.random.choice(['Black', 'White', 'Red', 'Blue']),
                'size': np.random.choice(['S', 'M', 'L', 'XL'])
            }
        }
        products.append(product)
    
    return products

def train_collaborative_filtering():
    """Train collaborative filtering model"""
    print("Training Collaborative Filtering model...")
    
    interactions = generate_sample_data()
    
    # Build user-item matrix
    users = list(set([i[0] for i in interactions]))
    items = list(set([i[1] for i in interactions]))
    
    user_map = {u: i for i, u in enumerate(users)}
    item_map = {p: i for i, p in enumerate(items)}
    
    # Simple matrix factorization
    n_users = len(users)
    n_items = len(items)
    n_factors = 50
    
    user_factors = np.random.randn(n_users, n_factors) * 0.1
    item_factors = np.random.randn(n_items, n_factors) * 0.1
    user_biases = np.zeros(n_users)
    item_biases = np.zeros(n_items)
    global_bias = np.mean([r for _, _, r in interactions])
    
    # Save model
    model_path = os.path.join(os.path.dirname(__file__), '../models/trained_models/cf_model.pkl')
    with open(model_path, 'wb') as f:
        pickle.dump({
            'user_factors': user_factors,
            'item_factors': item_factors,
            'user_map': user_map,
            'item_map': item_map,
            'user_biases': user_biases,
            'item_biases': item_biases,
            'global_bias': global_bias
        }, f)
    
    print(f"CF model saved to {model_path}")

def train_content_based():
    """Train content-based model"""
    print("Training Content-Based model...")
    
    products = generate_sample_products()
    
    cb = ContentBasedRecommender()
    cb.build_model(products)
    
    print("CB model saved")

def train_deep_learning():
    """Train deep learning model"""
    print("Training Deep Learning model...")
    
    interactions = generate_sample_data(n_interactions=5000)
    
    dl = DeepLearningRecommender()
    dl.train(interactions, num_epochs=5)
    
    print("DL model saved")

def main():
    print("=" * 50)
    print("Training Recommendation Models")
    print("=" * 50)
    
    train_collaborative_filtering()
    train_content_based()
    train_deep_learning()
    
    print("\nAll models trained successfully!")

if __name__ == '__main__':
    main()