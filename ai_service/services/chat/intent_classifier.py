 
from typing import Dict, List, Tuple
import re

class IntentClassifier:
    """Classify user intent from chat messages"""
    
    INTENTS = {
        'product_search': ['find', 'search', 'looking for', 'show me', 'products'],
        'product_info': ['price', 'cost', 'how much', 'details', 'specs', 'information'],
        'order_status': ['order', 'track', 'status', 'delivery', 'where is my'],
        'return_refund': ['return', 'refund', 'money back', 'exchange'],
        'shipping': ['shipping', 'delivery', 'ship', 'arrive', 'how long'],
        'payment': ['payment', 'pay', 'checkout', 'card', 'paypal'],
        'complaint': ['complaint', 'problem', 'issue', 'broken', 'damaged', 'wrong'],
        'greeting': ['hello', 'hi', 'hey', 'good morning', 'good afternoon'],
        'help': ['help', 'support', 'assist', 'guide'],
        'recommendation': ['recommend', 'suggestion', 'similar', 'like this']
    }
    
    def classify(self, text: str) -> Tuple[str, float]:
        """Classify the intent of a text"""
        text_lower = text.lower()
        scores = {}
        
        for intent, keywords in self.INTENTS.items():
            score = 0
            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
            scores[intent] = score / len(keywords) if keywords else 0
        
        # Get highest scoring intent
        if scores:
            best_intent = max(scores, key=scores.get)
            confidence = scores[best_intent]
            
            if confidence > 0:
                return best_intent, confidence
        
        return 'unknown', 0.0
    
    def extract_entities(self, text: str) -> Dict:
        """Extract entities from text"""
        entities = {}
        
        # Extract order number (e.g., ORD-20240101-ABC123)
        order_pattern = r'ORD-\d{8}-[A-Z0-9]{6}'
        order_match = re.search(order_pattern, text.upper())
        if order_match:
            entities['order_number'] = order_match.group()
        
        # Extract product name (simple heuristic)
        product_indicators = ['iphone', 'samsung', 'nike', 'adidas', 'laptop', 'phone']
        for indicator in product_indicators:
            if indicator in text.lower():
                entities['product_mention'] = indicator
        
        # Extract price
        price_pattern = r'\$?\d+(?:\.\d{2})?'
        price_match = re.search(price_pattern, text)
        if price_match and '$' in text:
            entities['price_mention'] = price_match.group()
        
        return entities