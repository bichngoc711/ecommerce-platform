 
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import numpy as np
import pickle
import os

class ChurnPredictor:
    """Predict customer churn probability"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.load_model()
    
    def load_model(self):
        """Load churn prediction model"""
        model_path = os.path.join(os.path.dirname(__file__), '../../models/trained_models/churn_model.pkl')
        
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                model_data = pickle.load(f)
                self.model = model_data.get('model')
                self.scaler = model_data.get('scaler')
    
    def predict_churn_probability(self, user_id: str, 
                                  user_data: Dict) -> Dict:
        """Predict churn probability for a user"""
        if not self.model:
            return {'probability': 0.1, 'risk_level': 'low'}
        
        # Extract features
        features = self._extract_features(user_data)
        
        # Scale features
        if self.scaler:
            features = self.scaler.transform([features])
        
        # Predict
        probability = self.model.predict_proba(features)[0][1]
        
        # Determine risk level
        if probability > 0.7:
            risk_level = 'high'
        elif probability > 0.4:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'probability': float(probability),
            'risk_level': risk_level,
            'features': self._get_feature_importance(features[0])
        }
    
    def _extract_features(self, user_data: Dict) -> List[float]:
        """Extract features for churn prediction"""
        features = []
        
        # Days since last activity
        last_active = user_data.get('last_active')
        if last_active:
            days_inactive = (datetime.now() - datetime.fromisoformat(last_active)).days
        else:
            days_inactive = 365
        features.append(days_inactive)
        
        # Total orders
        features.append(user_data.get('total_orders', 0))
        
        # Average order value
        features.append(user_data.get('avg_order_value', 0))
        
        # Days since last purchase
        last_purchase = user_data.get('last_purchase')
        if last_purchase:
            days_since_purchase = (datetime.now() - datetime.fromisoformat(last_purchase)).days
        else:
            days_since_purchase = 365
        features.append(days_since_purchase)
        
        # Session count last 30 days
        features.append(user_data.get('sessions_30d', 0))
        
        # Cart abandonment rate
        cart_views = user_data.get('cart_views', 0)
        purchases = user_data.get('total_orders', 0)
        if cart_views > 0:
            abandonment_rate = 1 - (purchases / cart_views)
        else:
            abandonment_rate = 1.0
        features.append(abandonment_rate)
        
        # Support tickets
        features.append(user_data.get('support_tickets', 0))
        
        # Returns count
        features.append(user_data.get('returns_count', 0))
        
        return features
    
    def _get_feature_importance(self, features: List[float]) -> Dict:
        """Get feature importance explanation"""
        return {
            'days_inactive': features[0],
            'total_orders': features[1],
            'avg_order_value': features[2],
            'days_since_purchase': features[3],
            'recent_sessions': features[4],
            'cart_abandonment': features[5]
        }
    
    def get_retention_recommendations(self, risk_level: str) -> List[str]:
        """Get retention recommendations based on risk level"""
        recommendations = {
            'high': [
                "Send personalized discount offer",
                "Trigger win-back email campaign",
                "Offer free shipping on next order"
            ],
            'medium': [
                "Send product recommendations based on history",
                "Invite to loyalty program",
                "Send newsletter with new arrivals"
            ],
            'low': [
                "Continue regular engagement",
                "Request product review",
                "Share social media content"
            ]
        }
        
        return recommendations.get(risk_level, [])