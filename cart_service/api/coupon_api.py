from flask import request, jsonify
from app import app
from domain.coupon import Coupon, DiscountType
from infrastructure.database import get_db
from infrastructure.repositories.coupon_repository import CouponRepository
from datetime import datetime, timedelta

def get_user_id_from_token() -> str:
    """Extract user_id from Authorization header"""
    import requests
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
    from infrastructure.repositories.cart_repository import CartRepository
    with get_db() as db:
        repo = CartRepository(db)
        return repo.get_or_create_cart(user_id)

# KHÔNG GỌI init_mock_coupons() Ở ĐÂY

@app.route('/api/coupons/validate', methods=['POST'])
def validate_coupon():
    """Validate a coupon code"""
    data = request.get_json()
    code = data.get('code')
    order_amount = data.get('order_amount', 0)
    
    if not code:
        return jsonify({'error': 'Coupon code is required'}), 400
    
    with get_db() as db:
        repo = CouponRepository(db)
        is_valid, message, discount = repo.validate_coupon(code, order_amount)
        
        if is_valid:
            coupon = repo.find_by_code(code)
            return jsonify({
                'valid': True,
                'message': message,
                'discount_amount': discount,
                'discount_type': coupon.discount_type.value if coupon.discount_type else None,
                'final_amount': order_amount - discount
            }), 200
        else:
            return jsonify({'valid': False, 'message': message}), 200

@app.route('/api/cart/coupon', methods=['POST'])
def apply_coupon_to_cart():
    """Apply coupon to cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    code = data.get('code')
    
    if not code:
        return jsonify({'error': 'Coupon code is required'}), 400
    
    from infrastructure.repositories.cart_repository import CartRepository
    
    with get_db() as db:
        cart_repo = CartRepository(db)
        coupon_repo = CouponRepository(db)
        
        cart = get_or_create_cart(user_id)
        
        if not cart.items:
            return jsonify({'error': 'Cart is empty'}), 400
        
        subtotal = sum(item.total_price for item in cart.items)
        is_valid, message, discount = coupon_repo.validate_coupon(code, subtotal)
        
        if not is_valid:
            return jsonify({'error': message}), 400
        
        cart_repo.apply_coupon(user_id, code.upper(), discount)
        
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
def remove_coupon_from_cart():
    """Remove coupon from cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    from infrastructure.repositories.cart_repository import CartRepository
    
    with get_db() as db:
        repo = CartRepository(db)
        cart = repo.remove_coupon(user_id)
        summary = repo.get_cart_summary(user_id)
        
        return jsonify({
            'message': 'Coupon removed',
            'cart': cart.to_dict(),
            'summary': summary
        }), 200

@app.route('/api/coupons', methods=['GET'])
def list_coupons():
    """List all available coupons"""
    with get_db() as db:
        repo = CouponRepository(db)
        coupons = repo.find_active_coupons()
        return jsonify({'coupons': [c.to_dict() for c in coupons]}), 200

@app.route('/api/coupons', methods=['POST'])
def create_coupon():
    """Create new coupon (admin only)"""
    data = request.get_json()
    
    required_fields = ['code', 'discount_type', 'discount_value']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    with get_db() as db:
        repo = CouponRepository(db)
        
        existing = repo.find_by_code(data['code'])
        if existing:
            return jsonify({'error': 'Coupon code already exists'}), 409
        
        coupon = repo.create_coupon(
            code=data['code'],
            discount_type=data['discount_type'],
            discount_value=float(data['discount_value']),
            min_order_amount=float(data.get('min_order_amount', 0)),
            max_discount_amount=float(data['max_discount_amount']) if data.get('max_discount_amount') else None,
            valid_until=datetime.fromisoformat(data['valid_until']) if data.get('valid_until') else None,
            usage_limit=int(data['usage_limit']) if data.get('usage_limit') else None
        )
        
        return jsonify({
            'message': 'Coupon created successfully',
            'coupon': coupon.to_dict()
        }), 201

@app.route('/api/coupons/init', methods=['POST'])
def init_coupons():
    """Initialize mock coupons (admin only)"""
    with get_db() as db:
        repo = CouponRepository(db)
        
        # Check if coupons exist
        existing = repo.find_all(limit=1)
        if existing:
            return jsonify({'message': 'Coupons already initialized'}), 200
        
        # Create mock coupons
        coupons_data = [
            {
                'code': 'WELCOME10',
                'discount_type': 'percentage',
                'discount_value': 10,
                'min_order_amount': 50,
                'max_discount_amount': 100,
                'valid_until': datetime.now() + timedelta(days=30)
            },
            {
                'code': 'SAVE20',
                'discount_type': 'fixed',
                'discount_value': 20,
                'min_order_amount': 100,
                'valid_until': datetime.now() + timedelta(days=60)
            },
            {
                'code': 'FREESHIP',
                'discount_type': 'fixed',
                'discount_value': 5,
                'min_order_amount': 0,
                'valid_until': datetime.now() + timedelta(days=90)
            }
        ]
        
        created = []
        for coupon_data in coupons_data:
            coupon = repo.create_coupon(
                code=coupon_data['code'],
                discount_type=coupon_data['discount_type'],
                discount_value=coupon_data['discount_value'],
                min_order_amount=coupon_data.get('min_order_amount', 0),
                max_discount_amount=coupon_data.get('max_discount_amount'),
                valid_until=coupon_data.get('valid_until')
            )
            created.append(coupon.code)
        
        return jsonify({
            'message': 'Coupons initialized',
            'created': created
        }), 201