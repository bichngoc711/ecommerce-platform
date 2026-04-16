from flask import request, jsonify
from app import app
from services.auth_service import AuthService
from services.jwt_service import JWTService

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        login_str = data.get('email') or data.get('username')
        password = data.get('password')
        
        if not login_str or not password:
            return jsonify({'error': 'Email/username and password are required'}), 400
        
        user = AuthService.login(login_str, password)
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        access_token = JWTService.create_access_token(user['id'], user['role'], user['email'])
        refresh_token = JWTService.create_refresh_token(user['id'])
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'user': user
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/refresh', methods=['POST'])
def refresh_token():
    """Refresh access token"""
    try:
        data = request.get_json()
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return jsonify({'error': 'Refresh token required'}), 400
        
        payload = JWTService.verify_token(refresh_token)
        if not payload or payload.get('type') != 'refresh':
            return jsonify({'error': 'Invalid refresh token'}), 401
        
        user_id = payload.get('sub')
        user = AuthService.get_user_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        access_token = JWTService.create_access_token(user['id'], user['role'], user['email'])
        
        return jsonify({
            'access_token': access_token,
            'token_type': 'Bearer'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """User logout endpoint"""
    return jsonify({'message': 'Logout successful'}), 200