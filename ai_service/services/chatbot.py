import os
import json
import chromadb
from sentence_transformers import SentenceTransformer
from .predictor import CustomerPredictor

class ChatbotService:
    def __init__(self):
        self.predictor = CustomerPredictor()
        self.encoder = None
        self.collection = None
        self._init_rag()
    
    def _init_rag(self):
        """Khởi tạo RAG với ChromaDB"""
        try:
            self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
            self.client = chromadb.Client()
            
            try:
                self.collection = self.client.create_collection("retail_kb")
            except:
                self.collection = self.client.get_collection("retail_kb")
            
            # Thêm knowledge base vào vector DB
            for segment, content in self.predictor.knowledge_base.items():
                text = f"{segment}: {content['advice']}"
                embedding = self.encoder.encode(text).tolist()
                
                try:
                    self.collection.add(
                        ids=[segment],
                        embeddings=[embedding],
                        metadatas=[{
                            "segment": segment,
                            "advice": content['advice'],
                            "discount_code": content.get('discount_code', '')
                        }]
                    )
                except:
                    pass
            
            print("✅ RAG Chatbot initialized")
        except Exception as e:
            print(f"⚠️ RAG initialization failed: {e}")
    
    def chat(self, user_id: str, message: str, history: List = None):
        """Chat với RAG"""
        
        # Dự đoán phân khúc khách hàng
        try:
            customer_id = int(user_id) if user_id.isdigit() else 37249
        except:
            customer_id = 37249
        
        prediction = self.predictor.predict(customer_id)
        
        # Truy xuất từ vector DB
        response_text = prediction['advice']
        if self.encoder and self.collection:
            try:
                query_embedding = self.encoder.encode([message]).tolist()
                results = self.collection.query(query_embeddings=query_embedding, n_results=1)
                if results['metadatas'] and results['metadatas'][0]:
                    response_text = results['metadatas'][0][0].get('advice', prediction['advice'])
            except:
                pass
        
        # Xử lý câu hỏi
        msg_lower = message.lower()
        
        if any(word in msg_lower for word in ['giảm giá', 'khuyến mãi', 'mã']):
            if prediction['discount_code']:
                response_text = f"🎫 Mã giảm giá dành cho bạn: **{prediction['discount_code']}**. {prediction['advice']}"
        
        elif any(word in msg_lower for word in ['sản phẩm', 'mua', 'gợi ý']):
            top_cats = prediction.get('top_categories', [])
            if top_cats:
                response_text = f"📊 Dựa trên lịch sử, bạn thường quan tâm: {', '.join(top_cats[:3])}. {prediction['advice']}"
        
        # Gợi ý sản phẩm
        recommendations = []
        if 'laptop' in msg_lower:
            recommendations = [
                {'product_id': '6d72ec0a-7709-421d-874c-8976720f4ce0', 'name': 'MacBook Pro 14"', 'price': 1999},
                {'product_id': 'cac83b7f-802b-4a58-b83e-e94ec4e5fa8b', 'name': 'Dell XPS 13', 'price': 1299},
            ]
        elif 'phone' in msg_lower or 'điện thoại' in msg_lower:
            recommendations = [
                {'product_id': 'fe182766-ddd6-4232-894d-6c0cbe93f641', 'name': 'iPhone 15 Pro', 'price': 999},
                {'product_id': '8d523dc6-7801-4f9d-b548-3bd08ccb3df7', 'name': 'Samsung S24 Ultra', 'price': 1199},
            ]
        
        return {
            'response': response_text,
            'recommendations': recommendations[:3],
            'follow_up_questions': ['Xem thêm sản phẩm?', 'Cần tư vấn gì thêm?'],
            'segment': prediction['segment']
        }