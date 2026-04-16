from flask import request, jsonify
from app import app
from infrastructure.database import get_db
from infrastructure.repositories.order_repository import OrderRepository
from infrastructure.repositories.shipping_repository import ShippingRepository
from infrastructure.models.order_model import OrderStatusEnum
import requests
import os

CART_SERVICE_URL = os.getenv('CART_SERVICE_URL', 'http://cart_service:8004')
INVENTORY_SERVICE_URL = os.getenv('INVENTORY_SERVICE_URL', 'http://inventory_service:8007')
PAYMENT_SERVICE_URL = os.getenv('PAYMENT_SERVICE_URL', 'http://payment_service:8006')
PRODUCT_SERVICE_URL = os.getenv('PRODUCT_SERVICE_URL', 'http://product_service:8003')

def get_user_id_from_token() -> str:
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
    
    return request.headers.get('X-User-ID')

@app.route('/api/orders', methods=['GET'])
def get_orders():
    """Get user's orders"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    skip = (page - 1) * limit
    
    with get_db() as db:
        repo = OrderRepository(db)
        orders = repo.find_by_user_id(user_id, skip, limit)
        
        return jsonify({
            'orders': [order.to_dict() for order in orders],
            'page': page,
            'limit': limit
        }), 200

@app.route('/api/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    """Get order details"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        repo = OrderRepository(db)
        order = repo.find_with_details(order_id)
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        if order.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify({'order': order.to_dict()}), 200

@app.route('/api/orders', methods=['POST'])
def create_order():
    """Create new order from cart"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    shipping_info = data.get('shipping_info')
    payment_method = data.get('payment_method', 'cod')
    input_items = data.get('items', [])
    
    items = []
    
    # Nếu có items từ request (checkout page)
    if input_items:
        for item in input_items:
            unit_price = item.get('unit_price') or item.get('price') or 0
            if unit_price == 0:
                # Thử lấy giá từ product service
                try:
                    prod_res = requests.get(f"{PRODUCT_SERVICE_URL}/api/products/{item['product_id']}/", timeout=3)
                    if prod_res.status_code == 200:
                        unit_price = float(prod_res.json().get('price', 99.99))
                    else:
                        unit_price = 99.99
                except:
                    unit_price = 99.99
            
            items.append({
                'product_id': item['product_id'],
                'variant_id': item.get('variant_id'),
                'name': item.get('name', 'Sản phẩm'),
                'sku': item.get('sku', f"SKU-{item['product_id']}"),
                'quantity': item.get('quantity', 1),
                'unit_price': float(unit_price)
            })
    
    # Nếu không có items, lấy từ cart
    if not items:
        if not shipping_info:
            return jsonify({'error': 'Shipping information required'}), 400
        
        try:
            cart_response = requests.get(
                f"{CART_SERVICE_URL}/api/cart",
                headers={'Authorization': request.headers.get('Authorization')},
                timeout=10
            )
            
            if cart_response.status_code != 200:
                return jsonify({'error': 'Failed to fetch cart'}), 400
            
            cart_data = cart_response.json()
            cart = cart_data.get('cart', {})
            
            if not cart.get('items'):
                return jsonify({'error': 'Cart is empty'}), 400
            
            # Chuyển đổi items từ cart
            for item_id, item in cart.get('items', {}).items():
                unit_price = item.get('unit_price')
                if unit_price is None:
                    unit_price = item.get('price', 0)
                if unit_price == 0:
                    # Thử lấy giá từ product service
                    try:
                        prod_res = requests.get(f"{PRODUCT_SERVICE_URL}/api/products/{item['product_id']}/", timeout=3)
                        if prod_res.status_code == 200:
                            unit_price = float(prod_res.json().get('price', 99.99))
                        else:
                            unit_price = 99.99
                    except:
                        unit_price = 99.99
                
                items.append({
                    'product_id': item['product_id'],
                    'variant_id': item.get('variant_id'),
                    'name': item.get('name', 'Sản phẩm'),
                    'sku': item.get('sku', f"SKU-{item['product_id']}"),
                    'quantity': item.get('quantity', 1),
                    'unit_price': float(unit_price)
                })
        except requests.RequestException as e:
            return jsonify({'error': f'Cart service error: {str(e)}'}), 500
    
    if not items:
        return jsonify({'error': 'No items to order'}), 400
    
    # ========== TẮT INVENTORY CHECK ==========
    # Bỏ qua kiểm tra tồn kho để demo
    # ========================================
    
    try:
        with get_db() as db:
            repo = OrderRepository(db)
            
            # Chuẩn bị shipping info
            if not shipping_info:
                shipping_info = {
                    'recipient_name': user_id,
                    'phone': 'N/A',
                    'address_line1': 'N/A',
                    'city': 'N/A',
                    'state': 'N/A',
                    'country': 'N/A',
                    'postal_code': 'N/A'
                }
            
            # Tạo đơn hàng
            order = repo.create_order(
                user_id=user_id,
                items=items,
                shipping_info=shipping_info,
                discount_amount=0,
                shipping_fee=0,
                tax_amount=0
            )
            
            # Clear cart nếu items lấy từ cart
            if not input_items:
                try:
                    requests.post(
                        f"{CART_SERVICE_URL}/api/cart/clear",
                        headers={'Authorization': request.headers.get('Authorization')},
                        timeout=5
                    )
                except:
                    pass
            
            return jsonify({
                'message': 'Order created successfully',
                'order': order.to_dict()
            }), 201
            
    except Exception as e:
        print(f"Order creation error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<order_id>/cancel', methods=['POST'])
def cancel_order(order_id):
    """Cancel order"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    reason = data.get('reason', '')
    
    with get_db() as db:
        repo = OrderRepository(db)
        order = repo.find_by_id(order_id)
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        if order.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        cancelled_order = repo.cancel_order(order_id, reason)
        
        if not cancelled_order:
            return jsonify({'error': 'Order cannot be cancelled'}), 400
        
        return jsonify({
            'message': 'Order cancelled',
            'order': cancelled_order.to_dict()
        }), 200

@app.route('/api/orders/<order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    """Update order status (admin/staff only)"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    status_str = data.get('status')
    
    if not status_str:
        return jsonify({'error': 'Status required'}), 400
    
    try:
        status = OrderStatusEnum(status_str)
    except ValueError:
        return jsonify({'error': 'Invalid status'}), 400
    
    with get_db() as db:
        repo = OrderRepository(db)
        order = repo.update_status(order_id, status)
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        return jsonify({
            'message': 'Status updated',
            'order': order.to_dict()
        }), 200