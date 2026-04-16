 
from flask import request, jsonify, Response
from app import app
from services.chat.rag_chatbot import RAGChatbot
from services.chat.intent_classifier import IntentClassifier
from services.behavior.user_behavior_tracker import UserBehaviorTracker
import json

chatbot = RAGChatbot()
classifier = IntentClassifier()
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

@app.route('/chat', methods=['POST'])
def chat():
    """Chat with AI assistant"""
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({'error': 'Message required'}), 400
    
    user_id = data.get('user_id') or get_user_id_from_request()
    message = data['message']
    context = data.get('context', {})
    
    # Classify intent
    intent, confidence = classifier.classify(message)
    entities = classifier.extract_entities(message)
    
    # Track chat event
    tracker.track_event(user_id, 'chat_message', {
        'message': message[:100],
        'intent': intent,
        'confidence': confidence
    })
    
    # Get response from chatbot
    response = chatbot.chat(user_id, message, context)
    
    # Add intent information
    response['intent'] = intent
    response['entities'] = entities
    
    return jsonify(response), 200

@app.route('/chat/stream', methods=['POST'])
def chat_stream():
    """Stream chat response"""
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({'error': 'Message required'}), 400
    
    user_id = data.get('user_id') or get_user_id_from_request()
    message = data['message']
    
    def generate():
        # Get response
        response = chatbot.chat(user_id, message)
        
        # Stream response word by word
        words = response['response'].split()
        for word in words:
            yield f"data: {json.dumps({'word': word})}\n\n"
        
        # Send recommendations
        if response.get('recommendations'):
            yield f"data: {json.dumps({'recommendations': response['recommendations']})}\n\n"
        
        yield "data: [DONE]\n\n"
    
    return Response(generate(), mimetype='text/event-stream')

@app.route('/chat/history', methods=['GET'])
def get_chat_history():
    """Get chat history for user"""
    user_id = get_user_id_from_request()
    
    history = chatbot.conversation_history.get(user_id, [])
    
    return jsonify({
        'user_id': user_id,
        'history': history,
        'count': len(history)
    }), 200

@app.route('/chat/clear', methods=['POST'])
def clear_chat_history():
    """Clear chat history"""
    user_id = get_user_id_from_request()
    
    chatbot.clear_history(user_id)
    
    return jsonify({
        'message': 'Chat history cleared'
    }), 200

@app.route('/chat/intents', methods=['GET'])
def get_supported_intents():
    """Get list of supported intents"""
    return jsonify({
        'intents': list(classifier.INTENTS.keys())
    }), 200