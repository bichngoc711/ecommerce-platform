from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys

# Thêm đường dẫn để import services
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__)
CORS(app)

# Import services
try:
    from services.recommender import RecommenderService
    from services.chatbot import ChatbotService
    from services.predictor import CustomerPredictor
    
    recommender = RecommenderService()
    chatbot = ChatbotService()
    predictor = CustomerPredictor()
    SERVICES_LOADED = True
    print("✅ All AI services loaded successfully")
except Exception as e:
    print(f"⚠️ Could not load AI services: {e}")
    SERVICES_LOADED = False
    recommender = None
    chatbot = None
    predictor = None

@app.route('/health', methods=['GET'])
def health():
    return {
        'status': 'healthy',
        'service': 'ai_service',
        'models_loaded': SERVICES_LOADED
    }, 200

# ============ RECOMMENDATION ============
@app.route('/recommend', methods=['POST'])
def recommend():
    """Get personalized recommendations using Deep Learning"""
    data = request.get_json() or {}
    user_id = data.get('user_id', 'anonymous')
    limit = data.get('limit', 10)
    context = data.get('context', {})
    
    if SERVICES_LOADED and recommender:
        try:
            recommendations = recommender.get_recommendations(user_id, limit, context)
        except Exception as e:
            print(f"Recommender error: {e}")
            recommendations = _mock_recommendations(limit)
    else:
        recommendations = _mock_recommendations(limit)
    
    return jsonify({'recommendations': recommendations}), 200

def _mock_recommendations(limit):
    return [
        {'product_id': 'fe182766-ddd6-4232-894d-6c0cbe93f641', 'name': 'iPhone 15 Pro', 'price': 999, 'reason': 'Sản phẩm phổ biến', 'score': 0.95},
        {'product_id': '6d72ec0a-7709-421d-874c-8976720f4ce0', 'name': 'MacBook Pro 14"', 'price': 1999, 'reason': 'Phù hợp với bạn', 'score': 0.88},
        {'product_id': 'd84214d8-18f2-4193-9593-de085e79b61a', 'name': 'Sony WH-1000XM5', 'price': 349, 'reason': 'Xu hướng', 'score': 0.82},
        {'product_id': '3b3291fa-72ee-48d0-887f-fdc108e4cb10', 'name': 'Nike Air Max 270', 'price': 150, 'reason': 'Có thể bạn thích', 'score': 0.78},
        {'product_id': '8d523dc6-7801-4f9d-b548-3bd08ccb3df7', 'name': 'Samsung S24 Ultra', 'price': 1199, 'reason': 'Đang hot', 'score': 0.75},
    ][:limit]

@app.route('/recommend/similar/<product_id>', methods=['GET'])
def similar_products(product_id):
    """Get similar products"""
    limit = int(request.args.get('limit', 6))
    
    if SERVICES_LOADED and recommender:
        try:
            similar = recommender.get_similar_products(product_id, limit)
        except:
            similar = _mock_similar(limit)
    else:
        similar = _mock_similar(limit)
    
    return jsonify({'similar_products': similar}), 200

def _mock_similar(limit):
    return [
        {'product_id': 'sim_001', 'name': 'Sản phẩm tương tự 1', 'price': 899, 'similarity_score': 0.92},
        {'product_id': 'sim_002', 'name': 'Sản phẩm tương tự 2', 'price': 1099, 'similarity_score': 0.87},
    ][:limit]

# ============ CHATBOT (RAG) ============
@app.route('/chat', methods=['POST'])
def chat():
    """Chat with AI assistant using customer prediction"""
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({'error': 'Message required'}), 400
    
    user_id = data.get('user_id', 'anonymous')
    message = data['message']
    
    # Dự đoán phân khúc khách hàng
    try:
        customer_id = int(user_id) if str(user_id).isdigit() else 80175
    except:
        customer_id = 80175
    
    if SERVICES_LOADED and predictor:
        try:
            prediction = predictor.predict(customer_id)
            segment = prediction.get('segment', 'New')
            advice = prediction.get('advice', 'Chào bạn! Tôi có thể giúp gì cho bạn?')
            discount = prediction.get('discount_code', '')
            top_categories = prediction.get('top_categories', [])
        except Exception as e:
            print(f"Predictor error: {e}")
            segment, advice, discount, top_categories = _mock_prediction()
    else:
        segment, advice, discount, top_categories = _mock_prediction()
    
    # Xử lý câu hỏi và tạo response thông minh
    msg_lower = message.lower()
    
    # Xác định response dựa trên câu hỏi
    if any(word in msg_lower for word in ['giảm giá', 'khuyến mãi', 'mã', 'coupon', 'discount']):
        if discount:
            response_text = f"🎫 Bạn thuộc nhóm **{segment}**. Mã giảm giá dành riêng cho bạn: **{discount}**. {advice}"
        else:
            response_text = f"🤖 Hiện chưa có mã giảm giá đặc biệt cho nhóm {segment}. {advice}"
    
    elif any(word in msg_lower for word in ['sản phẩm', 'mua', 'gợi ý', 'recommend']):
        if top_categories:
            cats = ', '.join(top_categories[:3])
            response_text = f"📊 Dựa trên lịch sử mua hàng (nhóm {segment}), bạn thường quan tâm đến: **{cats}**. {advice}"
        else:
            response_text = f"🤖 Bạn thuộc nhóm **{segment}**. {advice}"
    
    elif any(word in msg_lower for word in ['laptop', 'macbook', 'dell', 'xps']):
        response_text = f"💻 Tôi gợi ý cho bạn MacBook Pro 14\" (1999$) hoặc Dell XPS 13 (1299$). {advice}"
    
    elif any(word in msg_lower for word in ['phone', 'điện thoại', 'iphone', 'samsung', 'galaxy']):
        response_text = f"📱 Tôi gợi ý iPhone 15 Pro (999$) hoặc Samsung S24 Ultra (1199$). {advice}"
    
    elif any(word in msg_lower for word in ['tai nghe', 'headphone', 'audio', 'sony', 'buds']):
        response_text = f"🎧 Tôi gợi ý Sony WH-1000XM5 (349$) hoặc Samsung Galaxy Buds 2 Pro (199$). {advice}"
    
    elif any(word in msg_lower for word in ['giày', 'shoes', 'nike', 'adidas']):
        response_text = f"👟 Tôi gợi ý Nike Air Max 270 (150$) hoặc Adidas Ultraboost 22 (180$). {advice}"
    
    elif any(word in msg_lower for word in ['giá', 'price', 'bao nhiêu']):
        response_text = f"💰 Sản phẩm của chúng tôi có giá từ 35$ đến 1999$. Bạn muốn xem sản phẩm trong khoảng giá nào? {advice}"
    
    elif any(word in msg_lower for word in ['cảm ơn', 'thanks', 'thank']):
        response_text = f"🤖 Rất vui được giúp bạn! Chúc bạn mua sắm vui vẻ! 🛍️"
    
    else:
        response_text = f"🤖 Chào bạn! Bạn thuộc nhóm **{segment}**. {advice}"
    
    # Tạo gợi ý sản phẩm dựa trên câu hỏi
    recommendations = []
    if 'laptop' in msg_lower or 'macbook' in msg_lower or 'dell' in msg_lower:
        recommendations = [
            {'product_id': '6d72ec0a-7709-421d-874c-8976720f4ce0', 'name': 'MacBook Pro 14"', 'price': 1999},
            {'product_id': 'cac83b7f-802b-4a58-b83e-e94ec4e5fa8b', 'name': 'Dell XPS 13', 'price': 1299},
        ]
    elif 'phone' in msg_lower or 'điện thoại' in msg_lower or 'iphone' in msg_lower or 'samsung' in msg_lower:
        recommendations = [
            {'product_id': 'fe182766-ddd6-4232-894d-6c0cbe93f641', 'name': 'iPhone 15 Pro', 'price': 999},
            {'product_id': '8d523dc6-7801-4f9d-b548-3bd08ccb3df7', 'name': 'Samsung S24 Ultra', 'price': 1199},
        ]
    elif 'tai nghe' in msg_lower or 'headphone' in msg_lower or 'sony' in msg_lower:
        recommendations = [
            {'product_id': 'd84214d8-18f2-4193-9593-de085e79b61a', 'name': 'Sony WH-1000XM5', 'price': 349},
            {'product_id': 'dbc6e9e7-1c47-439f-9fd0-0c14a57743a4', 'name': 'Samsung Galaxy Buds 2 Pro', 'price': 199},
        ]
    elif 'giày' in msg_lower or 'shoes' in msg_lower or 'nike' in msg_lower:
        recommendations = [
            {'product_id': '3b3291fa-72ee-48d0-887f-fdc108e4cb10', 'name': 'Nike Air Max 270', 'price': 150},
            {'product_id': '2b985ed9-33c5-4b35-bc24-40028f5a58c3', 'name': 'Adidas Ultraboost 22', 'price': 180},
        ]
    
    return jsonify({
        'response': response_text,
        'recommendations': recommendations[:3],
        'follow_up_questions': ['Xem thêm sản phẩm?', 'Cần tư vấn gì thêm?', 'Sản phẩm tương tự?'],
        'segment': segment
    }), 200

def _mock_prediction():
    return 'Regular', '', 'REGULAR10', ['Electronics', 'Clothing']

# ============ CUSTOMER PREDICTION ============
@app.route('/predict/<customer_id>', methods=['GET'])
def predict_customer(customer_id):
    """Predict customer segment using LSTM model"""
    try:
        customer_id = int(customer_id)
    except ValueError:
        return jsonify({'error': 'Invalid customer ID'}), 400
    
    if SERVICES_LOADED and predictor:
        try:
            result = predictor.predict(customer_id)
        except:
            result = _mock_prediction_result(customer_id)
    else:
        result = _mock_prediction_result(customer_id)
    
    return jsonify(result), 200

def _mock_prediction_result(customer_id):
    return {
        'customer_id': customer_id,
        'segment': 'Regular',
        'confidence': 0.85,
        'advice': 'Chào bạn! Sản phẩm bạn đang xem đang có chương trình giảm giá 15%.',
        'discount_code': 'REGULAR10',
        'top_categories': ['Electronics', 'Clothing']
    }

# ============ SEMANTIC SEARCH ============
@app.route('/search', methods=['GET'])
def semantic_search():
    """Semantic search for products"""
    query = request.args.get('q', '')
    limit = int(request.args.get('limit', 20))
    
    if not query:
        return jsonify({'error': 'Query required'}), 400
    
    # Forward to Product Service
    import requests
    try:
        res = requests.get(f"http://product_service:8003/api/products/search/?q={query}&limit={limit}", timeout=5)
        if res.status_code == 200:
            return jsonify(res.json()), 200
    except:
        pass
    
    # Mock fallback
    results = [
        {'product_id': 'search_001', 'name': f'Kết quả cho "{query}" 1', 'score': 0.95},
        {'product_id': 'search_002', 'name': f'Kết quả cho "{query}" 2', 'score': 0.88},
    ][:limit]
    
    return jsonify({'query': query, 'results': results}), 200

# ============ KNOWLEDGE BASE INFO ============
@app.route('/kb/<segment>', methods=['GET'])
def get_knowledge_base(segment):
    """Get knowledge base info for a segment"""
    if SERVICES_LOADED and predictor and hasattr(predictor, 'knowledge_base'):
        kb_info = predictor.knowledge_base.get(segment, {})
    else:
        kb_info = {
            'Regular': {'advice': 'Giảm giá 15%', 'discount_code': 'REGULAR10'},
            'Premium': {'advice': 'Ưu đãi VIP', 'discount_code': 'PREMIUM20'},
            'New': {'advice': 'Giảm 10% đơn đầu', 'discount_code': 'WELCOME'}
        }.get(segment, {})
    
    return jsonify(kb_info), 200

@app.route('/kb', methods=['GET'])
def list_segments():
    """List all customer segments"""
    if SERVICES_LOADED and predictor and hasattr(predictor, 'knowledge_base'):
        segments = list(predictor.knowledge_base.keys())
    else:
        segments = ['Regular', 'Premium', 'New']
    
    return jsonify({'segments': segments}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)