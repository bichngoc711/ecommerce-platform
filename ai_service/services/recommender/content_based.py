 
import numpy as np
from typing import List, Dict, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os
import json

class ContentBasedRecommender:
    """Content-Based Recommender using product features"""
    
    def __init__(self):
        self.product_features = {}
        self.product_vectors = None
        self.product_ids = []
        self.vectorizer = None
        self.feature_matrix = None
        self.load_model()
    
    def load_model(self):
        """Load pre-trained model"""
        model_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/cb_model.pkl')
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
                self.product_features = model_data.get('product_features', {})
                self.product_ids = model_data.get('product_ids', [])
                self.vectorizer = model_data.get('vectorizer')
                self.feature_matrix = model_data.get('feature_matrix')
    
    def _build_feature_text(self, product: Dict) -> str:
        """Build text representation of product features"""
        texts = []
        
        if product.get('name'):
            texts.append(product['name'] * 3)
        if product.get('description'):
            texts.append(product['description'] * 2)
        if product.get('category'):
            texts.append(product['category'] * 2)
        if product.get('brand'):
            texts.append(product['brand'] * 2)
        
        # Add attributes
        attrs = product.get('attributes', {})
        for key, value in attrs.items():
            texts.append(f"{key}:{value}")
        
        # Add specifications
        specs = product.get('specifications', {})
        for key, value in specs.items():
            texts.append(f"{key}:{value}")
        
        return ' '.join(texts)
    
    def build_model(self, products: List[Dict]):
        """Build content-based model from product data"""
        self.product_ids = [p['id'] for p in products]
        self.product_features = {p['id']: p for p in products}
        
        # Build feature texts
        texts = [self._build_feature_text(p) for p in products]
        
        # Create TF-IDF vectors
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.feature_matrix = self.vectorizer.fit_transform(texts)
        
        # Save model
        model_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/cb_model.pkl')
        with open(model_path, 'wb') as f:
            pickle.dump({
                'product_features': self.product_features,
                'product_ids': self.product_ids,
                'vectorizer': self.vectorizer,
                'feature_matrix': self.feature_matrix
            }, f)
    
    def get_similar_products(self, product_id: str, n: int = 10) -> List[Tuple[str, float]]:
        """Get similar products based on content"""
        if product_id not in self.product_ids:
            return []
        
        idx = self.product_ids.index(product_id)
        product_vec = self.feature_matrix[idx]
        
        similarities = cosine_similarity(product_vec, self.feature_matrix).flatten()
        
        # Get top N similar (excluding itself)
        similar_indices = similarities.argsort()[::-1][1:n+1]
        
        return [(self.product_ids[i], float(similarities[i])) for i in similar_indices]
    
    def recommend_from_history(self, viewed_products: List[str], n: int = 10) -> List[Tuple[str, float]]:
        """Recommend products based on user's viewing history"""
        if not viewed_products:
            return []
        
        # Get valid viewed products
        valid_viewed = [pid for pid in viewed_products if pid in self.product_ids]
        if not valid_viewed:
            return []
        
        # Get indices of viewed products
        indices = [self.product_ids.index(pid) for pid in valid_viewed]
        
        # Average the vectors of viewed products
        viewed_vectors = self.feature_matrix[indices]
        user_profile = viewed_vectors.mean(axis=0)
        
        # Calculate similarities
        similarities = cosine_similarity(user_profile, self.feature_matrix).flatten()
        
        # Exclude already viewed products
        for idx in indices:
            similarities[idx] = -1
        
        # Get top N
        top_indices = similarities.argsort()[::-1][:n]
        
        return [(self.product_ids[i], float(similarities[i])) for i in top_indices if similarities[i] > 0]
    
    def search_by_text(self, query: str, n: int = 20) -> List[Tuple[str, float]]:
        """Search products by text query"""
        if self.vectorizer is None or self.feature_matrix is None:
            return []
        
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.feature_matrix).flatten()
        
        top_indices = similarities.argsort()[::-1][:n]
        
        return [(self.product_ids[i], float(similarities[i])) for i in top_indices if similarities[i] > 0]