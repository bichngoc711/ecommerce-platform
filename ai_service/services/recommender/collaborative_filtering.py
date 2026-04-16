 
import numpy as np
from typing import List, Dict, Tuple
from collections import defaultdict
import pickle
import os

class CollaborativeFiltering:
    """Collaborative Filtering using Matrix Factorization (SVD)"""
    
    def __init__(self):
        self.user_factors = None
        self.item_factors = None
        self.user_map = {}
        self.item_map = {}
        self.reverse_user_map = {}
        self.reverse_item_map = {}
        self.global_bias = 0
        self.user_biases = None
        self.item_biases = None
        self.load_model()
    
    def load_model(self):
        """Load pre-trained model"""
        model_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/cf_model.pkl')
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
                self.user_factors = model_data['user_factors']
                self.item_factors = model_data['item_factors']
                self.user_map = model_data['user_map']
                self.item_map = model_data['item_map']
                self.reverse_user_map = {v: k for k, v in self.user_map.items()}
                self.reverse_item_map = {v: k for k, v in self.item_map.items()}
                self.global_bias = model_data.get('global_bias', 0)
                self.user_biases = model_data.get('user_biases', np.zeros(len(self.user_map)))
                self.item_biases = model_data.get('item_biases', np.zeros(len(self.item_map)))
    
    def _get_internal_user_id(self, user_id: str) -> int:
        """Convert external user ID to internal index"""
        if user_id not in self.user_map:
            return -1
        return self.user_map[user_id]
    
    def _get_internal_item_id(self, item_id: str) -> int:
        """Convert external item ID to internal index"""
        if item_id not in self.item_map:
            return -1
        return self.item_map[item_id]
    
    def predict_rating(self, user_id: str, item_id: str) -> float:
        """Predict rating for a user-item pair"""
        u = self._get_internal_user_id(user_id)
        i = self._get_internal_item_id(item_id)
        
        if u == -1 or i == -1:
            return self.global_bias
        
        prediction = self.global_bias + self.user_biases[u] + self.item_biases[i]
        prediction += np.dot(self.user_factors[u], self.item_factors[i])
        
        return max(1.0, min(5.0, prediction))
    
    def recommend(self, user_id: str, n: int = 10, exclude_items: List[str] = None) -> List[Tuple[str, float]]:
        """Generate recommendations for a user"""
        u = self._get_internal_user_id(user_id)
        
        if u == -1:
            return self._get_popular_items(n, exclude_items)
        
        exclude_set = set(exclude_items) if exclude_items else set()
        
        scores = []
        for item_id, i in self.item_map.items():
            if item_id in exclude_set:
                continue
            
            pred = self.global_bias + self.user_biases[u] + self.item_biases[i]
            pred += np.dot(self.user_factors[u], self.item_factors[i])
            scores.append((item_id, pred))
        
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:n]
    
    def _get_popular_items(self, n: int, exclude_items: List[str] = None) -> List[Tuple[str, float]]:
        """Get popular items for cold-start users"""
        item_popularity = []
        for item_id, i in self.item_map.items():
            pop_score = self.item_biases[i] - self.item_biases.mean()
            item_popularity.append((item_id, float(pop_score)))
        
        item_popularity.sort(key=lambda x: x[1], reverse=True)
        return item_popularity[:n]
    
    def get_similar_items(self, item_id: str, n: int = 10) -> List[Tuple[str, float]]:
        """Find similar items based on item factors"""
        i = self._get_internal_item_id(item_id)
        if i == -1:
            return []
        
        item_vec = self.item_factors[i]
        similarities = []
        
        for other_id, j in self.item_map.items():
            if other_id == item_id:
                continue
            
            other_vec = self.item_factors[j]
            sim = np.dot(item_vec, other_vec) / (np.linalg.norm(item_vec) * np.linalg.norm(other_vec) + 1e-8)
            similarities.append((other_id, float(sim)))
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:n]
    
    def get_similar_users(self, user_id: str, n: int = 10) -> List[Tuple[str, float]]:
        """Find similar users based on user factors"""
        u = self._get_internal_user_id(user_id)
        if u == -1:
            return []
        
        user_vec = self.user_factors[u]
        similarities = []
        
        for other_id, v in self.user_map.items():
            if other_id == user_id:
                continue
            
            other_vec = self.user_factors[v]
            sim = np.dot(user_vec, other_vec) / (np.linalg.norm(user_vec) * np.linalg.norm(other_vec) + 1e-8)
            similarities.append((other_id, float(sim)))
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:n]