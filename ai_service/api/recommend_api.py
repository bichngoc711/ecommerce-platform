 
from flask import request, jsonify
from app import app
from services.recommender.hybrid_recommender import HybridRecommender
from services.behavior.user_behavior_tracker import UserBehaviorTracker

recommender = HybridRecommender()
tracker = UserBehaviorTracker()

def get_user_id_from_request() -> str:
    """Extract user ID from request"""
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            import requests
            response = requests.get(
                'http://auth_service:8001/api/auth/verify',
                headers={'Authorization': auth_header},
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('user', {}).get('id')
        except:
            pass
    
    return request.headers.get('X-User-ID', request.remote_addr)

@app.route('/recommend', methods=['POST'])
def get_recommendations():
    """Get personalized product recommendations"""
    data = request.get_json() or {}
    user_id = data.get('user_id') or get_user_id_from_request()
    limit = data.get('limit', 10)
    context = data.get('context', {})
    
    # Track recommendation request
    tracker.track_event(user_id, 'recommendation_request', {
        'limit': limit,
        'context': context
    })
    
    recommendations = recommender.recommend(user_id, limit, context)
    
    return jsonify({
        'user_id': user_id,
        'recommendations': recommendations,
        'count': len(recommendations)
    }), 200

@app.route('/recommend/similar/<product_id>', methods=['GET'])
def get_similar_products(product_id):
    """Get similar products"""
    limit = int(request.args.get('limit', 10))
    
    similar = recommender.get_similar_products(product_id, limit)
    
    return jsonify({
        'product_id': product_id,
        'similar_products': similar
    }), 200

@app.route('/recommend/trending', methods=['GET'])
def get_trending_products():
    """Get trending products"""
    limit = int(request.args.get('limit', 10))
    
    trending = tracker.get_trending_products(limit)
    
    return jsonify({
        'trending': trending
    }), 200

@app.route('/recommend/personalized-feed', methods=['GET'])
def get_personalized_feed():
    """Get personalized product feed"""
    user_id = get_user_id_from_request()
    limit = int(request.args.get('limit', 20))
    
    feed = recommender.get_personalized_feed(user_id, limit)
    
    return jsonify({
        'user_id': user_id,
        'feed': feed
    }), 200