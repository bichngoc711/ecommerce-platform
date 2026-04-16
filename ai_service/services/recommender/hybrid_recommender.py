 
from typing import List, Dict, Tuple, Optional
import numpy as np
from .collaborative_filtering import CollaborativeFiltering
from .content_based import ContentBasedRecommender
from .deep_learning_model import DeepLearningRecommender

class HybridRecommender:
    """Hybrid Recommender combining multiple approaches"""
    
    def __init__(self):
        self.cf = CollaborativeFiltering()
        self.cb = ContentBasedRecommender()
        self.dl = DeepLearningRecommender()
        
        # Weights for each recommender
        self.weights = {
            'cf': 0.35,
            'cb': 0.25,
            'dl': 0.40
        }
    
    def recommend(self, user_id: str, n: int = 10, 
                  context: Dict = None) -> List[Dict]:
        """Generate hybrid recommendations"""
        recommendations = {}
        
        # Get recommendations from each model
        cf_recs = self.cf.recommend(user_id, n * 2)
        cb_recs = self.cb.recommend_from_history(
            context.get('viewed_products', []) if context else [], 
            n * 2
        )
        dl_recs = self.dl.recommend(user_id, n * 2)
        
        # Combine scores
        for item_id, score in cf_recs:
            recommendations[item_id] = recommendations.get(item_id, 0) + score * self.weights['cf']
        
        for item_id, score in cb_recs:
            recommendations[item_id] = recommendations.get(item_id, 0) + score * self.weights['cb']
        
        for item_id, score in dl_recs:
            recommendations[item_id] = recommendations.get(item_id, 0) + score * self.weights['dl']
        
        # Apply context boosting
        if context:
            recommendations = self._apply_context_boosting(recommendations, context)
        
        # Sort and return top N
        sorted_items = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {
                'product_id': item_id,
                'score': score,
                'reason': self._get_recommendation_reason(item_id, cf_recs, cb_recs, dl_recs)
            }
            for item_id, score in sorted_items[:n]
        ]
    
    def _apply_context_boosting(self, recommendations: Dict, context: Dict) -> Dict:
        """Apply boosting based on context"""
        boosted = recommendations.copy()
        
        # Boost by category
        if context.get('preferred_categories'):
            # This would require fetching product categories
            pass
        
        # Boost by price range
        if context.get('price_range'):
            # This would require fetching product prices
            pass
        
        # Boost by recently viewed
        if context.get('recently_viewed'):
            similar_items = set()
            for item_id in context['recently_viewed'][:3]:
                similar = self.cb.get_similar_products(item_id, 5)
                for sim_id, sim_score in similar:
                    similar_items.add(sim_id)
            
            for item_id in similar_items:
                if item_id in boosted:
                    boosted[item_id] *= 1.2
        
        return boosted
    
    def _get_recommendation_reason(self, item_id: str, 
                                   cf_recs: List, cb_recs: List, 
                                   dl_recs: List) -> str:
        """Generate explanation for recommendation"""
        reasons = []
        
        cf_items = [item[0] for item in cf_recs[:5]]
        cb_items = [item[0] for item in cb_recs[:5]]
        dl_items = [item[0] for item in dl_recs[:5]]
        
        if item_id in cf_items:
            reasons.append("Popular among similar users")
        if item_id in cb_items:
            reasons.append("Matches your interests")
        if item_id in dl_items:
            reasons.append("Recommended for you")
        
        return reasons[0] if reasons else "You might like this"
    
    def get_similar_products(self, product_id: str, n: int = 10) -> List[Dict]:
        """Get similar products using hybrid approach"""
        cf_similar = self.cf.get_similar_items(product_id, n * 2)
        cb_similar = self.cb.get_similar_products(product_id, n * 2)
        
        combined = {}
        for item_id, score in cf_similar:
            combined[item_id] = combined.get(item_id, 0) + score * 0.5
        
        for item_id, score in cb_similar:
            combined[item_id] = combined.get(item_id, 0) + score * 0.5
        
        sorted_items = sorted(combined.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {'product_id': item_id, 'similarity_score': score}
            for item_id, score in sorted_items[:n]
        ]
    
    def get_personalized_feed(self, user_id: str, n: int = 20) -> List[Dict]:
        """Get personalized product feed"""
        return self.recommend(user_id, n)