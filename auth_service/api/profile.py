from flask import request, jsonify
from app import app
from services.auth_service import AuthService
from services.jwt_service import JWTService

def get_current_user():
    """Get current user from token"""
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    
    token = JWTService.get_token_from_header(auth_header)
    if not token:
        return None
    
    payload = JWTService.verify_token(token)
    if not payload:
        return None
    
    user_id = payload.get('sub')
    return AuthService.get_user_by_id(user_id)

@app.route('/api/auth/profile', methods=['GET'])
def get_profile():
    """Get current user profile"""
    user = get_current_user()
    
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    return jsonify({'user': user}), 200

@app.route('/api/auth/change-password', methods=['POST'])
def change_password():
    """Change user password"""
    user = get_current_user()
    
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        
        if not old_password or not new_password:
            return jsonify({'error': 'Old and new password are required'}), 400
        
        success = AuthService.change_password(user['id'], old_password, new_password)
        
        if not success:
            return jsonify({'error': 'Invalid old password'}), 400
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/verify', methods=['GET'])
def verify_token():
    """Verify if token is valid"""
    user = get_current_user()
    
    if not user:
        return jsonify({'valid': False}), 401
    
    return jsonify({
        'valid': True,
        'user': user
    }), 200