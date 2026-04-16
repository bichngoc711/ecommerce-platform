 
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import numpy as np

class PurchasePatternAnalyzer:
    """Analyze purchase patterns"""
    
    def analyze_purchase_history(self, purchases: List[Dict]) -> Dict:
        """Analyze user's purchase history"""
        if not purchases:
            return {'has_history': False}
        
        analysis = {
            'has_history': True,
            'total_purchases': len(purchases),
            'total_spent': sum(p.get('amount', 0) for p in purchases),
            'avg_order_value': 0,
            'purchase_frequency_days': 0,
            'preferred_categories': [],
            'preferred_brands': [],
            'price_sensitivity': 'medium',
            'loyalty_score': 0
        }
        
        # Calculate averages
        if purchases:
            analysis['avg_order_value'] = analysis['total_spent'] / len(purchases)
        
        # Calculate purchase frequency
        if len(purchases) >= 2:
            dates = sorted([datetime.fromisoformat(p['date']) for p in purchases])
            intervals = [(dates[i+1] - dates[i]).days for i in range(len(dates)-1)]
            analysis['purchase_frequency_days'] = int(np.mean(intervals))
        
        # Analyze categories and brands
        category_counts = defaultdict(int)
        brand_counts = defaultdict(int)
        
        for purchase in purchases:
            for item in purchase.get('items', []):
                category_counts[item.get('category', 'unknown')] += 1
                brand_counts[item.get('brand', 'unknown')] += 1
        
        analysis['preferred_categories'] = sorted(
            category_counts.items(), key=lambda x: x[1], reverse=True
        )[:3]
        analysis['preferred_brands'] = sorted(
            brand_counts.items(), key=lambda x: x[1], reverse=True
        )[:3]
        
        # Determine price sensitivity
        prices = [p.get('amount', 0) for p in purchases]
        if prices:
            avg_price = np.mean(prices)
            std_price = np.std(prices)
            
            if std_price / avg_price < 0.2:
                analysis['price_sensitivity'] = 'low'
            elif std_price / avg_price > 0.5:
                analysis['price_sensitivity'] = 'high'
        
        # Calculate loyalty score
        analysis['loyalty_score'] = self._calculate_loyalty_score(purchases)
        
        return analysis
    
    def _calculate_loyalty_score(self, purchases: List[Dict]) -> float:
        """Calculate customer loyalty score"""
        score = 0.0
        
        if len(purchases) >= 5:
            score += 0.3
        elif len(purchases) >= 2:
            score += 0.15
        
        total_spent = sum(p.get('amount', 0) for p in purchases)
        if total_spent > 1000:
            score += 0.3
        elif total_spent > 500:
            score += 0.2
        elif total_spent > 100:
            score += 0.1
        
        # Check recency
        if purchases:
            latest = max(datetime.fromisoformat(p['date']) for p in purchases)
            days_since = (datetime.now() - latest).days
            if days_since < 30:
                score += 0.4
            elif days_since < 90:
                score += 0.2
        
        return min(score, 1.0)
    
    def find_frequently_bought_together(self, purchases: List[Dict], 
                                        min_support: float = 0.1) -> List[Tuple]:
        """Find frequently bought together items (Market Basket Analysis)"""
        # Count co-occurrences
        co_occurrence = defaultdict(int)
        item_counts = defaultdict(int)
        
        for purchase in purchases:
            items = [item['product_id'] for item in purchase.get('items', [])]
            
            for item in items:
                item_counts[item] += 1
            
            for i, item1 in enumerate(items):
                for item2 in items[i+1:]:
                    pair = tuple(sorted([item1, item2]))
                    co_occurrence[pair] += 1
        
        # Calculate support and confidence
        total_orders = len(purchases)
        results = []
        
        for (item1, item2), count in co_occurrence.items():
            support = count / total_orders
            confidence = count / item_counts[item1]
            
            if support >= min_support:
                results.append({
                    'items': [item1, item2],
                    'support': support,
                    'confidence': confidence
                })
        
        return sorted(results, key=lambda x: x['confidence'], reverse=True)