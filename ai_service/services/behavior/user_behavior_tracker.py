 
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
import os
import redis
import numpy as np

class UserBehaviorTracker:
    """Track and analyze user behavior"""
    
    def __init__(self):
        self.redis_client = None
        self._init_redis()
    
    def _init_redis(self):
        """Initialize Redis connection"""
        try:
            self.redis_client = redis.Redis(
                host=os.environ.get('REDIS_HOST', 'redis'),
                port=int(os.environ.get('REDIS_PORT', 6379)),
                db=2,
                decode_responses=True
            )
        except Exception as e:
            print(f"Redis connection error: {e}")
    
    def track_event(self, user_id: str, event_type: str, 
                    event_data: Dict) -> bool:
        """Track a user behavior event"""
        if not self.redis_client:
            return False
        
        event = {
            'user_id': user_id,
            'event_type': event_type,
            'timestamp': datetime.now().isoformat(),
            'data': event_data
        }
        
        # Store in Redis stream
        self.redis_client.xadd(
            'user_events',
            {'data': json.dumps(event)},
            maxlen=10000
        )
        
        # Update user session
        self._update_session(user_id, event)
        
        # Update real-time metrics
        self._update_realtime_metrics(user_id, event)
        
        return True
    
    def _update_session(self, user_id: str, event: Dict):
        """Update user session data"""
        session_key = f"session:{user_id}"
        session = self.redis_client.get(session_key)
        
        if session:
            session_data = json.loads(session)
        else:
            session_data = {
                'user_id': user_id,
                'start_time': datetime.now().isoformat(),
                'events': [],
                'pages_viewed': set(),
                'products_viewed': set(),
                'products_added_to_cart': set()
            }
        
        session_data['events'].append({
            'type': event['event_type'],
            'timestamp': event['timestamp'],
            'data': event.get('data', {})
        })
        
        if event['event_type'] == 'view_product':
            session_data['products_viewed'].add(event['data'].get('product_id'))
        elif event['event_type'] == 'add_to_cart':
            session_data['products_added_to_cart'].add(event['data'].get('product_id'))
        elif event['event_type'] == 'page_view':
            session_data['pages_viewed'].add(event['data'].get('page'))
        
        # Convert sets to lists for JSON
        session_data['products_viewed'] = list(session_data['products_viewed'])
        session_data['products_added_to_cart'] = list(session_data['products_added_to_cart'])
        session_data['pages_viewed'] = list(session_data['pages_viewed'])
        
        self.redis_client.setex(session_key, 3600, json.dumps(session_data))
    
    def _update_realtime_metrics(self, user_id: str, event: Dict):
        """Update real-time metrics"""
        event_type = event['event_type']
        
        if event_type == 'view_product':
            product_id = event['data'].get('product_id')
            if product_id:
                self.redis_client.zincrby('trending_products', 1, product_id)
                self.redis_client.expire('trending_products', 3600)
        
        elif event_type == 'add_to_cart':
            product_id = event['data'].get('product_id')
            if product_id:
                self.redis_client.zincrby('popular_cart_items', 1, product_id)
        
        elif event_type == 'purchase':
            # Record purchase for recommendations
            self.redis_client.sadd(f"user_purchases:{user_id}", event['data'].get('product_id'))
    
    def get_user_session(self, user_id: str) -> Optional[Dict]:
        """Get current user session"""
        if not self.redis_client:
            return None
        
        session = self.redis_client.get(f"session:{user_id}")
        return json.loads(session) if session else None
    
    def get_trending_products(self, limit: int = 10) -> List[Dict]:
        """Get trending products"""
        if not self.redis_client:
            return []
        
        trending = self.redis_client.zrevrange(
            'trending_products', 0, limit - 1, withscores=True
        )
        
        return [
            {'product_id': pid, 'score': score}
            for pid, score in trending
        ]
    
    def get_user_affinity(self, user_id: str) -> Dict:
        """Calculate user affinity scores"""
        affinity = {
            'categories': {},
            'brands': {},
            'price_range': {'min': 0, 'max': 1000}
        }
        
        # Get user's viewed products
        session = self.get_user_session(user_id)
        if session:
            viewed = session.get('products_viewed', [])
            # This would query product service for details
        
        # Get user's purchases
        if self.redis_client:
            purchases = self.redis_client.smembers(f"user_purchases:{user_id}")
            # Analyze purchase patterns
        
        return affinity
    
    def track_event_batch(self, events: List[Dict]) -> bool:
        """Track multiple events in batch"""
        for event in events:
            self.track_event(
                event['user_id'],
                event['event_type'],
                event.get('data', {})
            )
        return True