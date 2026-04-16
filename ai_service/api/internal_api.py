 
from flask import request, jsonify
from app import app
from services.recommender.hybrid_recommender import HybridRecommender
from services.chat.rag_chatbot import RAGChatbot
from services.knowledge_graph.graph_builder import KnowledgeGraphBuilder

recommender = HybridRecommender()
chatbot = RAGChatbot()
kg_builder = KnowledgeGraphBuilder()

# Internal API key for service-to-service communication
INTERNAL_API_KEY = "internal-service-key-2024"

def require_api_key(f):
    def wrapper(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if api_key != INTERNAL_API_KEY:
            return jsonify({'error': 'Invalid API key'}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route('/internal/recommendations', methods=['POST'])
@require_api_key
def internal_get_recommendations():
    """Internal endpoint for getting recommendations"""
    data = request.get_json()
    user_id = data.get('user_id')
    limit = data.get('limit', 10)
    product_ids = data.get('product_ids', [])
    
    recommendations = recommender.recommend(user_id, limit)
    
    # Filter to only requested products if specified
    if product_ids:
        recommendations = [r for r in recommendations if r['product_id'] in product_ids]
    
    return jsonify({
        'recommendations': recommendations
    }), 200

@app.route('/internal/chat/build-index', methods=['POST'])
@require_api_key
def build_chat_index():
    """Build chat knowledge base index"""
    data = request.get_json()
    products = data.get('products', [])
    faqs = data.get('faqs', [])
    
    chatbot.build_knowledge_base(products, faqs)
    
    return jsonify({
        'message': 'Chat index built successfully',
        'products_count': len(products),
        'faqs_count': len(faqs)
    }), 200

@app.route('/internal/kg/build', methods=['POST'])
@require_api_key
def build_kg():
    """Build knowledge graph"""
    data = request.get_json()
    products = data.get('products', [])
    
    kg_builder.build_product_graph(products)
    
    return jsonify({
        'message': 'Knowledge graph built',
        'products_count': len(products)
    }), 200

@app.route('/internal/kg/user-interactions', methods=['POST'])
@require_api_key
def add_user_interactions():
    """Add user interactions to knowledge graph"""
    data = request.get_json()
    user_id = data.get('user_id')
    interactions = data.get('interactions', [])
    
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400
    
    kg_builder.add_user_interactions(user_id, interactions)
    
    return jsonify({
        'message': 'User interactions added',
        'user_id': user_id,
        'count': len(interactions)
    }), 200

@app.route('/internal/models/status', methods=['GET'])
@require_api_key
def get_models_status():
    """Get status of all AI models"""
    import os
    
    models_path = os.path.join(os.path.dirname(__file__), '../models/trained_models')
    models = {}
    
    if os.path.exists(models_path):
        for file in os.listdir(models_path):
            models[file] = os.path.exists(os.path.join(models_path, file))
    
    return jsonify({
        'models': models,
        'models_loaded': {
            'recommender': recommender.dl.model is not None,
            'semantic_search': chatbot.index is not None,
            'knowledge_graph': kg_builder.driver is not None
        }
    }), 200