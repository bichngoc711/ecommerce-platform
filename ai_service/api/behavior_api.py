 
from flask import request, jsonify
from app import app
from services.behavior.user_behavior_tracker import UserBehaviorTracker
from services.behavior.session_analyzer import SessionAnalyzer
from services.behavior.purchase_pattern import PurchasePatternAnalyzer
from services.behavior.churn_prediction import ChurnPredictor

tracker = UserBehaviorTracker()
session_analyzer = SessionAnalyzer()
purchase_analyzer = PurchasePatternAnalyzer()
churn_predictor = ChurnPredictor()

def get_user_id_from_request() -> str:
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

@app.route('/behavior/track', methods=['POST'])
def track_behavior():
    """Track user behavior event"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    user_id = data.get('user_id') or get_user_id_from_request()
    event_type = data.get('event_type')
    event_data = data.get('data', {})
    
    if not event_type:
        return jsonify({'error': 'event_type required'}), 400
    
    success = tracker.track_event(user_id, event_type, event_data)
    
    return jsonify({
        'success': success,
        'user_id': user_id,
        'event_type': event_type
    }), 200 if success else 500

@app.route('/behavior/track/batch', methods=['POST'])
def track_behavior_batch():
    """Track multiple behavior events"""
    data = request.get_json()
    
    if not data or 'events' not in data:
        return jsonify({'error': 'events array required'}), 400
    
    events = data['events']
    
    # Add user_id if not present
    default_user_id = get_user_id_from_request()
    for event in events:
        if 'user_id' not in event:
            event['user_id'] = default_user_id
    
    success = tracker.track_event_batch(events)
    
    return jsonify({
        'success': success,
        'count': len(events)
    }), 200 if success else 500

@app.route('/behavior/session', methods=['GET'])
def get_current_session():
    """Get current user session analysis"""
    user_id = get_user_id_from_request()
    
    session = tracker.get_user_session(user_id)
    
    if not session:
        return jsonify({'error': 'No active session'}), 404
    
    analysis = session_analyzer.analyze_session(session)
    
    return jsonify({
        'user_id': user_id,
        'session': session,
        'analysis': analysis
    }), 200

@app.route('/behavior/affinity', methods=['GET'])
def get_user_affinity():
    """Get user affinity scores"""
    user_id = get_user_id_from_request()
    
    affinity = tracker.get_user_affinity(user_id)
    
    return jsonify({
        'user_id': user_id,
        'affinity': affinity
    }), 200

@app.route('/behavior/purchase-patterns', methods=['GET'])
def get_purchase_patterns():
    """Analyze purchase patterns"""
    user_id = get_user_id_from_request()
    
    # Get purchase history from request or database
    data = request.get_json() or {}
    purchases = data.get('purchases', [])
    
    analysis = purchase_analyzer.analyze_purchase_history(purchases)
    
    return jsonify({
        'user_id': user_id,
        'analysis': analysis
    }), 200

@app.route('/behavior/frequently-bought-together', methods=['POST'])
def get_frequently_bought_together():
    """Find frequently bought together items"""
    data = request.get_json()
    
    if not data or 'purchases' not in data:
        return jsonify({'error': 'purchases array required'}), 400
    
    purchases = data['purchases']
    min_support = data.get('min_support', 0.1)
    
    results = purchase_analyzer.find_frequently_bought_together(purchases, min_support)
    
    return jsonify({
        'results': results,
        'min_support': min_support
    }), 200

@app.route('/behavior/churn-prediction', methods=['POST'])
def predict_churn():
    """Predict churn probability"""
    user_id = get_user_id_from_request()
    data = request.get_json() or {}
    
    prediction = churn_predictor.predict_churn_probability(user_id, data)
    
    # Get retention recommendations
    recommendations = churn_predictor.get_retention_recommendations(
        prediction['risk_level']
    )
    prediction['recommendations'] = recommendations
    
    return jsonify({
        'user_id': user_id,
        'prediction': prediction
    }), 200

@app.route('/behavior/trending', methods=['GET'])
def get_trending():
    """Get trending products and categories"""
    limit = int(request.args.get('limit', 10))
    
    products = tracker.get_trending_products(limit)
    
    return jsonify({
        'trending_products': products
    }), 200