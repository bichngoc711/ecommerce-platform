import os
import numpy as np
import pandas as pd
import joblib
import json
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

class CustomerPredictor:
    """Dự đoán phân khúc khách hàng dùng LSTM"""
    
    def __init__(self):
        self.model = None
        self.le_category = None
        self.le_segment = None
        self.knowledge_base = {}
        self.df = None
        self._load_models()
    
    def _load_models(self):
        """Load model và dữ liệu đã train"""
        base_path = os.path.join(os.path.dirname(__file__), '../models/trained_models')
        data_path = os.path.join(os.path.dirname(__file__), '../data')
        
        try:
            # Load model LSTM
            self.model = load_model(os.path.join(base_path, 'model_behavior.h5'), compile=False)
            
            # Load label encoders
            self.le_category = joblib.load(os.path.join(base_path, 'label_encoder_category.pkl'))
            self.le_segment = joblib.load(os.path.join(base_path, 'label_encoder_segment.pkl'))
            
            # Load knowledge base
            with open(os.path.join(base_path, 'knowledge_base.json'), 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
            
            # Load dữ liệu khách hàng
            self.df = pd.read_csv(os.path.join(data_path, 'retail_data.csv'), sep=';')
            
            # Xử lý Amount
            def clean_amount(value):
                if isinstance(value, str):
                    return pd.to_numeric(value.replace('.', ''), errors='coerce')
                return value
            
            self.df['Amount_clean'] = self.df['Amount'].apply(clean_amount)
            
            print("✅ CustomerPredictor loaded successfully")
        except Exception as e:
            print(f"⚠️ Could not load models: {e}")
    
    def predict(self, customer_id):
        """Dự đoán phân khúc khách hàng"""
        if self.model is None:
            return self._mock_predict(customer_id)
        
        customer_data = self.df[self.df['Customer_ID'] == customer_id]
        
        if len(customer_data) == 0:
            return self._mock_predict(customer_id)
        
        # Lấy chuỗi danh mục
        categories = customer_data['Product_Category'].values
        
        # Mã hóa
        try:
            encoded = self.le_category.transform(categories)
        except ValueError:
            known_cats = [c for c in categories if c in self.le_category.classes_]
            if len(known_cats) == 0:
                return self._mock_predict(customer_id)
            encoded = self.le_category.transform(known_cats)
        
        # Padding
        padded = pad_sequences([encoded], maxlen=20, padding='post', truncating='post')
        
        # Dự đoán
        pred = self.model.predict(padded, verbose=0)
        pred_class = np.argmax(pred[0])
        pred_segment = self.le_segment.inverse_transform([pred_class])[0]
        confidence = float(np.max(pred[0]))
        
        # Lấy thông tin từ KB
        kb_info = self.knowledge_base.get(pred_segment, {})
        
        # Thống kê
        total_spent = customer_data['Amount_clean'].sum()
        top_categories = customer_data['Product_Category'].value_counts().head(3).to_dict()
        
        return {
            'customer_id': customer_id,
            'segment': pred_segment,
            'confidence': confidence,
            'total_spent': float(total_spent),
            'total_transactions': len(customer_data),
            'advice': kb_info.get('advice', 'Chào bạn! Bạn cần tư vấn gì không?'),
            'discount_code': kb_info.get('discount_code', ''),
            'top_categories': list(top_categories.keys())
        }
    
    def _mock_predict(self, customer_id):
        """Mock prediction khi không có model"""
        return {
            'customer_id': customer_id,
            'segment': 'New',
            'confidence': 0.8,
            'total_spent': 0,
            'total_transactions': 0,
            'advice': 'Chào mừng bạn đến với cửa hàng! Nhập mã WELCOME để nhận giảm 10%.',
            'discount_code': 'WELCOME',
            'top_categories': []
        }