import random
import requests
import os
from typing import List, Dict
from .predictor import CustomerPredictor

PRODUCT_SERVICE_URL = os.getenv('PRODUCT_SERVICE_URL', 'http://product_service:8003')

class RecommenderService:
    def __init__(self):
        self.predictor = CustomerPredictor()
    
    def get_recommendations(self, user_id: str, limit: int = 10, context: Dict = None) -> List[Dict]:
        """Get AI-powered recommendations based on customer segment"""
        
        # Dự đoán phân khúc khách hàng
        try:
            customer_id = int(user_id) if user_id.isdigit() else random.randint(30000, 90000)
        except:
            customer_id = random.randint(30000, 90000)
        
        prediction = self.predictor.predict(customer_id)
        segment = prediction['segment']
        top_categories = prediction.get('top_categories', [])
        
        # Lấy sản phẩm từ Product Service
        recommendations = []
        try:
            # Ưu tiên sản phẩm từ top categories
            for category in top_categories[:2]:
                res = requests.get(
                    f"{PRODUCT_SERVICE_URL}/api/products/search/?q={category}", 
                    timeout=5
                )
                if res.status_code == 200:
                    products = res.json().get('results', [])
                    for p in products[:limit//2]:
                        recommendations.append({
                            'product_id': p['id'],
                            'name': p['name'],
                            'price': p['price'],
                            'reason': f'Dựa trên sở thích {category} của bạn',
                            'score': prediction['confidence']
                        })
            
            # Bổ sung sản phẩm phổ biến
            if len(recommendations) < limit:
                res = requests.get(f"{PRODUCT_SERVICE_URL}/api/products/?limit={limit}", timeout=5)
                if res.status_code == 200:
                    products = res.json().get('results', [])
                    for p in products:
                        if p['id'] not in [r['product_id'] for r in recommendations]:
                            recommendations.append({
                                'product_id': p['id'],
                                'name': p['name'],
                                'price': p['price'],
                                'reason': f'Gợi ý cho khách hàng {segment}',
                                'score': prediction['confidence']
                            })
                            if len(recommendations) >= limit:
                                break
        except Exception as e:
            print(f"Error fetching products: {e}")
        
        # Thêm lời khuyên từ AI
        if recommendations:
            recommendations[0]['ai_advice'] = prediction['advice']
            recommendations[0]['discount_code'] = prediction['discount_code']
        
        return recommendations[:limit]
    
    def get_similar_products(self, product_id: str, limit: int = 10) -> List[Dict]:
        """Get similar products"""
        try:
            res = requests.get(f"{PRODUCT_SERVICE_URL}/api/products/{product_id}/", timeout=5)
            if res.status_code == 200:
                product = res.json()
                category_id = product.get('category_id')
                
                res2 = requests.get(
                    f"{PRODUCT_SERVICE_URL}/api/products/?category={category_id}&limit={limit+1}", 
                    timeout=5
                )
                if res2.status_code == 200:
                    similar = [p for p in res2.json().get('results', []) if p['id'] != product_id][:limit]
                    return [{
                        'product_id': p['id'],
                        'name': p['name'],
                        'price': p['price'],
                        'similarity_score': 0.85
                    } for p in similar]
        except Exception as e:
            print(f"Error: {e}")
        
        return []