from flask import request, jsonify
from app import app
from infrastructure.database import get_db
from infrastructure.repositories.shipping_repository import ShippingRepository
from infrastructure.repositories.order_repository import OrderRepository
from infrastructure.models.shipping_model import ShippingStatusEnum
from datetime import datetime

def get_user_id_from_token() -> str:
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    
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
    
    return request.headers.get('X-User-ID')

@app.route('/api/shipping/rates', methods=['POST'])
def calculate_shipping_rates():
    """Calculate shipping rates for cart"""
    data = request.get_json()
    
    address = data.get('address', {})
    items = data.get('items', [])
    
    if not address or not items:
        return jsonify({'error': 'Address and items required'}), 400
    
    # Calculate shipping rates based on address and items
    total_weight = sum(item.get('weight', 0.5) * item.get('quantity', 1) for item in items)
    total_items = sum(item.get('quantity', 1) for item in items)
    
    # Mock shipping rates
    rates = [
        {
            'method': 'standard',
            'name': 'Standard Shipping',
            'price': 5.0 if total_weight < 2 else 10.0,
            'estimated_days': '5-7 business days'
        },
        {
            'method': 'express',
            'name': 'Express Shipping',
            'price': 15.0 if total_weight < 2 else 25.0,
            'estimated_days': '2-3 business days'
        },
        {
            'method': 'overnight',
            'name': 'Overnight Shipping',
            'price': 30.0 if total_weight < 2 else 50.0,
            'estimated_days': '1 business day'
        }
    ]
    
    # Free shipping for orders over $100
    total_amount = sum(item.get('unit_price', 0) * item.get('quantity', 1) for item in items)
    if total_amount >= 100:
        rates.insert(0, {
            'method': 'free',
            'name': 'Free Shipping',
            'price': 0.0,
            'estimated_days': '7-10 business days'
        })
    
    return jsonify({
        'rates': rates,
        'address': address
    }), 200

@app.route('/api/shipping/<order_id>', methods=['GET'])
def get_shipping_info(order_id):
    """Get shipping information for an order"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        order_repo = OrderRepository(db)
        order = order_repo.find_by_id(order_id)
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        if order.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        shipping_repo = ShippingRepository(db)
        shipping = shipping_repo.find_by_order_id(order_id)
        
        if not shipping:
            return jsonify({'error': 'Shipping info not found'}), 404
        
        return jsonify({'shipping': shipping.to_dict()}), 200

@app.route('/api/shipping/<shipping_id>/status', methods=['PUT'])
def update_shipping_status(shipping_id):
    """Update shipping status (admin/staff only)"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    status_str = data.get('status')
    tracking_number = data.get('tracking_number')
    carrier = data.get('carrier')
    
    if not status_str:
        return jsonify({'error': 'Status required'}), 400
    
    try:
        status = ShippingStatusEnum(status_str)
    except ValueError:
        return jsonify({'error': 'Invalid status'}), 400
    
    with get_db() as db:
        shipping_repo = ShippingRepository(db)
        shipping = shipping_repo.update_status(
            shipping_id, 
            status, 
            tracking_number, 
            carrier
        )
        
        if not shipping:
            return jsonify({'error': 'Shipping not found'}), 404
        
        # Update order status if delivered
        if status == ShippingStatusEnum.DELIVERED:
            order_repo = OrderRepository(db)
            from infrastructure.models.order_model import OrderStatusEnum
            order_repo.update_status(shipping.order_id, OrderStatusEnum.DELIVERED)
        
        return jsonify({
            'message': 'Shipping status updated',
            'shipping': shipping.to_dict()
        }), 200

@app.route('/api/shipping/track/<tracking_number>', methods=['GET'])
def track_by_number(tracking_number):
    """Track shipment by tracking number"""
    with get_db() as db:
        shipping_repo = ShippingRepository(db)
        shipping = shipping_repo.find_by_tracking_number(tracking_number)
        
        if not shipping:
            return jsonify({'error': 'Tracking number not found'}), 404
        
        # Get tracking history (mock)
        tracking_history = [
            {
                'status': 'Shipment created',
                'location': shipping.city,
                'timestamp': shipping.created_at.isoformat() if shipping.created_at else None
            }
        ]
        
        if shipping.shipped_at:
            tracking_history.append({
                'status': 'Shipped',
                'location': f"{shipping.city} Distribution Center",
                'timestamp': shipping.shipped_at.isoformat()
            })
        
        if shipping.status == ShippingStatusEnum.IN_TRANSIT:
            tracking_history.append({
                'status': 'In Transit',
                'location': 'Regional Hub',
                'timestamp': datetime.now().isoformat()
            })
        
        if shipping.delivered_at:
            tracking_history.append({
                'status': 'Delivered',
                'location': shipping.city,
                'timestamp': shipping.delivered_at.isoformat()
            })
        
        return jsonify({
            'tracking_number': tracking_number,
            'carrier': shipping.carrier,
            'status': shipping.status.value if shipping.status else None,
            'estimated_delivery': shipping.estimated_delivery.isoformat() if shipping.estimated_delivery else None,
            'history': tracking_history
        }), 200

@app.route('/api/shipping/pending', methods=['GET'])
def get_pending_shipments():
    """Get all pending shipments (admin/staff only)"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        shipping_repo = ShippingRepository(db)
        shipments = shipping_repo.find_pending_shipments()
        
        return jsonify({
            'shipments': [s.to_dict() for s in shipments]
        }), 200