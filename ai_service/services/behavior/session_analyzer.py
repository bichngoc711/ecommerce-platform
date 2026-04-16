 
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import numpy as np

class SessionAnalyzer:
    """Analyze user sessions"""
    
    def analyze_session(self, session: Dict) -> Dict:
        """Analyze a user session"""
        events = session.get('events', [])
        
        if not events:
            return {'bounce': True}
        
        analysis = {
            'duration_seconds': self._calculate_duration(events),
            'pages_viewed': len(session.get('pages_viewed', [])),
            'products_viewed': len(session.get('products_viewed', [])),
            'products_added_to_cart': len(session.get('products_added_to_cart', [])),
            'event_count': len(events),
            'bounce': len(events) <= 2,
            'conversion_likelihood': 0.0,
            'engagement_score': 0.0
        }
        
        # Calculate engagement score
        analysis['engagement_score'] = self._calculate_engagement(events)
        
        # Predict conversion likelihood
        analysis['conversion_likelihood'] = self._predict_conversion(analysis)
        
        return analysis
    
    def _calculate_duration(self, events: List[Dict]) -> int:
        """Calculate session duration in seconds"""
        if len(events) < 2:
            return 0
        
        first = datetime.fromisoformat(events[0]['timestamp'])
        last = datetime.fromisoformat(events[-1]['timestamp'])
        
        return int((last - first).total_seconds())
    
    def _calculate_engagement(self, events: List[Dict]) -> float:
        """Calculate engagement score"""
        score = 0.0
        
        for event in events:
            event_type = event.get('type', '')
            
            if event_type == 'page_view':
                score += 1
            elif event_type == 'view_product':
                score += 3
            elif event_type == 'add_to_cart':
                score += 10
            elif event_type == 'search':
                score += 5
            elif event_type == 'purchase':
                score += 50
        
        return min(score / 100, 1.0)
    
    def _predict_conversion(self, analysis: Dict) -> float:
        """Predict conversion likelihood"""
        score = 0.0
        
        if analysis['products_viewed'] > 3:
            score += 0.2
        if analysis['products_added_to_cart'] > 0:
            score += 0.4
        if analysis['engagement_score'] > 0.3:
            score += 0.2
        if analysis['duration_seconds'] > 300:
            score += 0.2
        
        return min(score, 1.0)