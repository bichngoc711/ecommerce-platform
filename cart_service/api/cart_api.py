from flask import request, jsonify
from app import app
from infrastructure.database import get_db
from infrastructure.repositories.cart_repository import CartRepository
from infrastructure.repositories.coupon_repository import CouponRepository
import requests
import os

PRODUCT_SERVICE_URL = os.getenv('PRODUCT_SERVICE_URL', 'http://product_service:8003')

def get_user_id_from_token() -> str:
    """Extract user_id from Authorization header"""
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    
    try:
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
    
    return request.headers.get('X-User-ID', 'anonymous')

def get_or_create_cart(user_id: str):
    """Get existing cart or create new one"""
    with get_db() as db:
        repo = CartRepository(db)
        return repo.get_or_create_cart(user_id)

def get_product_info(product_id: str, variant_id: str = None) -> dict:
    """Fetch product info from Product Service"""
    try:
        url = f"{PRODUCT_SERVICE_URL}/api/products/{product_id}/"
        headers = {'Host': 'localhost'}
        response = requests.get(url, headers=headers, timeout=5)
        
        if response.status_code == 200:
            product = response.json()
            
            variant_info = None
            if variant_id:
                for variant in product.get('variants', []):
                    if variant['id'] == variant_id:
                        variant_info = variant
                        break
            
            name = variant_info['name'] if variant_info else product.get('name', 'Unknown')
            price = float(variant_info.get('price', 0)) if variant_info else float(product.get('price', 0))
            
            return {
                'name': name,
                'price': price,
                'image_url': None,
                'attributes': variant_info.get('attributes', {}) if variant_info else {}
            }
    except Exception as e:
        print(f"Error fetching product: {e}")
    
    return {'name': 'Unknown', 'price': 0, 'image_url': None, 'attributes': {}}

@app.route('/api/cart', methods=['GET'])
def get_cart():
    """Get current user's cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        repo = CartRepository(db)
        cart = repo.get_or_create_cart(user_id)
        summary = repo.get_cart_summary(user_id)
        
        return jsonify({
            'cart': cart.to_dict(),
            'summary': summary
        }), 200

@app.route('/api/cart/items', methods=['POST'])
def add_to_cart():
    """Add item to cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    product_id = data.get('product_id')
    variant_id = data.get('variant_id')
    quantity = data.get('quantity', 1)
    
    if not product_id:
        return jsonify({'error': 'product_id is required'}), 400
    
    if quantity <= 0:
        return jsonify({'error': 'quantity must be positive'}), 400
    
    product_info = get_product_info(product_id, variant_id)
    
    with get_db() as db:
        repo = CartRepository(db)
        cart = repo.add_item(
            user_id=user_id,
            product_id=product_id,
            variant_id=variant_id,
            name=product_info['name'],
            quantity=quantity,
            unit_price=product_info['price'],
            image_url=product_info['image_url'],
            attributes=product_info['attributes']
        )
        summary = repo.get_cart_summary(user_id)
        
        return jsonify({
            'message': 'Item added to cart',
            'cart': cart.to_dict(),
            'summary': summary
        }), 200

@app.route('/api/cart/items/<product_id>', methods=['PUT'])
def update_cart_item(product_id):
    """Update item quantity in cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    quantity = data.get('quantity')
    variant_id = request.args.get('variant_id')
    
    if quantity is None:
        return jsonify({'error': 'quantity is required'}), 400
    
    with get_db() as db:
        repo = CartRepository(db)
        cart = repo.update_item_quantity(user_id, product_id, quantity, variant_id)
        
        if not cart:
            return jsonify({'error': 'Item not found in cart'}), 404
        
        summary = repo.get_cart_summary(user_id)
        
        return jsonify({
            'message': 'Cart updated',
            'cart': cart.to_dict(),
            'summary': summary
        }), 200

@app.route('/api/cart/items/<product_id>', methods=['DELETE'])
def remove_from_cart(product_id):
    """Remove item from cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    variant_id = request.args.get('variant_id')
    
    with get_db() as db:
        repo = CartRepository(db)
        cart = repo.remove_item(user_id, product_id, variant_id)
        
        if not cart:
            return jsonify({'error': 'Item not found in cart'}), 404
        
        summary = repo.get_cart_summary(user_id)
        
        return jsonify({
            'message': 'Item removed from cart',
            'cart': cart.to_dict(),
            'summary': summary
        }), 200

@app.route('/api/cart/clear', methods=['POST'])
def clear_cart():
    """Clear all items from cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        repo = CartRepository(db)
        repo.clear_cart(user_id)
        cart = repo.get_or_create_cart(user_id)
        
        return jsonify({
            'message': 'Cart cleared',
            'cart': cart.to_dict()
        }), 200

@app.route('/api/cart/coupon', methods=['POST'])
def apply_coupon():
    """Apply coupon to cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    code = data.get('code')
    
    if not code:
        return jsonify({'error': 'Coupon code is required'}), 400
    
    with get_db() as db:
        cart_repo = CartRepository(db)
        coupon_repo = CouponRepository(db)
        
        cart = cart_repo.find_by_user_id(user_id)
        if not cart or not cart.items:
            return jsonify({'error': 'Cart is empty'}), 400
        
        subtotal = sum(item.total_price for item in cart.items)
        is_valid, message, discount = coupon_repo.validate_coupon(code, subtotal)
        
        if not is_valid:
            return jsonify({'error': message}), 400
        
        cart_repo.apply_coupon(user_id, code.upper(), discount)
        coupon_repo.increment_usage(code)
        
        cart = cart_repo.find_by_user_id(user_id)
        summary = cart_repo.get_cart_summary(user_id)
        
        return jsonify({
            'message': 'Coupon applied successfully',
            'coupon_code': code.upper(),
            'discount_amount': discount,
            'cart': cart.to_dict(),
            'summary': summary
        }), 200

@app.route('/api/cart/coupon', methods=['DELETE'])
def remove_coupon():
    """Remove coupon from cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        repo = CartRepository(db)
        cart = repo.remove_coupon(user_id)
        summary = repo.get_cart_summary(user_id)
        
        return jsonify({
            'message': 'Coupon removed',
            'cart': cart.to_dict(),
            'summary': summary
        }), 200