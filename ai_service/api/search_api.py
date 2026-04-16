 
from flask import request, jsonify
from app import app
from services.search.semantic_search import SemanticSearch
from services.search.image_search import ImageSearch
from services.search.voice_search import VoiceSearch
from services.behavior.user_behavior_tracker import UserBehaviorTracker

semantic_search = SemanticSearch()
image_search = ImageSearch()
voice_search = VoiceSearch()
tracker = UserBehaviorTracker()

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

@app.route('/search', methods=['GET'])
def search_products():
    """Semantic search for products"""
    query = request.args.get('q', '')
    limit = int(request.args.get('limit', 20))
    user_id = get_user_id_from_request()
    
    if not query:
        return jsonify({'error': 'Query parameter required'}), 400
    
    # Track search event
    tracker.track_event(user_id, 'search', {
        'query': query,
        'limit': limit
    })
    
    # Get filters
    filters = {}
    if request.args.get('category'):
        filters['category'] = request.args.get('category')
    if request.args.get('brand'):
        filters['brand'] = request.args.get('brand')
    if request.args.get('min_price'):
        filters['min_price'] = float(request.args.get('min_price'))
    if request.args.get('max_price'):
        filters['max_price'] = float(request.args.get('max_price'))
    
    results = semantic_search.search(query, limit, filters if filters else None)
    
    return jsonify({
        'query': query,
        'results': results,
        'count': len(results)
    }), 200

@app.route('/search/image', methods=['POST'])
def search_by_image():
    """Search products by image"""
    if 'image' not in request.files:
        image_url = request.json.get('image_url') if request.json else None
        if not image_url:
            return jsonify({'error': 'Image file or URL required'}), 400
        results = image_search.search_by_image_url(image_url)
    else:
        image_file = request.files['image']
        from PIL import Image
        image = Image.open(image_file)
        results = image_search.search_by_image(image)
    
    return jsonify({
        'results': results,
        'count': len(results)
    }), 200

@app.route('/search/voice', methods=['POST'])
def search_by_voice():
    """Voice search"""
    if 'audio' not in request.files:
        return jsonify({'error': 'Audio file required'}), 400
    
    audio_file = request.files['audio']
    audio_data = audio_file.read()
    language = request.form.get('language', 'en-US')
    
    result = voice_search.search_by_voice(audio_data, language)
    
    if result['success']:
        # Perform semantic search with transcribed query
        search_results = semantic_search.search(result['query'], 20)
        result['results'] = search_results
    
    return jsonify(result), 200

@app.route('/search/suggest', methods=['GET'])
def get_search_suggestions():
    """Get search suggestions/autocomplete"""
    query = request.args.get('q', '')
    limit = int(request.args.get('limit', 10))
    
    # Get similar queries
    suggestions = semantic_search.get_similar_queries(query, limit)
    
    return jsonify({
        'query': query,
        'suggestions': suggestions
    }), 200