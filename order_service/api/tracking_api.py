 
from flask import request, jsonify
from app import app
from infrastructure.database import get_db
from infrastructure.repositories.order_repository import OrderRepository
from infrastructure.repositories.shipping_repository import ShippingRepository
from datetime import datetime, timedelta

@app.route('/api/tracking/<order_number>', methods=['GET'])
def track_order(order_number):
    """Track order by order number (public)"""
    with get_db() as db:
        order_repo = OrderRepository(db)
        order = order_repo.find_by_order_number(order_number)
        
        if not order:
            return jsonify({'error': 'Order not found'}), 404
        
        tracking_info = {
            'order_number': order.order_number,
            'status': order.status.value if order.status else None,
            'created_at': order.created_at.isoformat() if order.created_at else None,
            'estimated_delivery': None,
            'tracking_number': None,
            'carrier': None,
            'history': []
        }
        
        if order.shipping:
            tracking_info['estimated_delivery'] = order.shipping.estimated_delivery.isoformat() if order.shipping.estimated_delivery else None
            tracking_info['tracking_number'] = order.shipping.tracking_number
            tracking_info['carrier'] = order.shipping.carrier
            
            # Build tracking history
            history = [
                {
                    'status': 'Order Placed',
                    'description': 'Your order has been placed',
                    'timestamp': order.created_at.isoformat()
                }
            ]
            
            if order.confirmed_at:
                history.append({
                    'status': 'Order Confirmed',
                    'description': 'Your order has been confirmed',
                    'timestamp': order.confirmed_at.isoformat()
                })
            
            if order.shipping.shipped_at:
                history.append({
                    'status': 'Shipped',
                    'description': f'Package shipped via {order.shipping.carrier or "carrier"}',
                    'timestamp': order.shipping.shipped_at.isoformat()
                })
            
            if order.shipping.status and order.shipping.status.value == 'in_transit':
                history.append({
                    'status': 'In Transit',
                    'description': 'Package is in transit to destination',
                    'timestamp': datetime.now().isoformat()
                })
            
            if order.delivered_at:
                history.append({
                    'status': 'Delivered',
                    'description': 'Package has been delivered',
                    'timestamp': order.delivered_at.isoformat()
                })
            
            if order.cancelled_at:
                history.append({
                    'status': 'Cancelled',
                    'description': 'Order has been cancelled',
                    'timestamp': order.cancelled_at.isoformat()
                })
            
            tracking_info['history'] = history
        
        return jsonify({'tracking': tracking_info}), 200

@app.route('/api/tracking/updates', methods=['POST'])
def webhook_tracking_update():
    """Webhook for carrier tracking updates"""
    data = request.get_json()
    api_key = request.headers.get('X-API-Key')
    
    # Validate API key
    if api_key != 'carrier-webhook-secret':
        return jsonify({'error': 'Invalid API key'}), 401
    
    tracking_number = data.get('tracking_number')
    status = data.get('status')
    location = data.get('location')
    timestamp = data.get('timestamp')
    
    if not tracking_number:
        return jsonify({'error': 'Tracking number required'}), 400
    
    with get_db() as db:
        shipping_repo = ShippingRepository(db)
        shipping = shipping_repo.find_by_tracking_number(tracking_number)
        
        if not shipping:
            return jsonify({'error': 'Shipment not found'}), 404
        
        # Map carrier status to internal status
        status_mapping = {
            'picked_up': 'shipped',
            'in_transit': 'in_transit',
            'out_for_delivery': 'out_for_delivery',
            'delivered': 'delivered',
            'exception': 'failed'
        }
        
        internal_status = status_mapping.get(status)
        if internal_status:
            from infrastructure.models.shipping_model import ShippingStatusEnum
            shipping_repo.update_status(
                shipping.id,
                ShippingStatusEnum(internal_status)
            )
            
            # Update order status if delivered
            if internal_status == 'delivered':
                order_repo = OrderRepository(db)
                from infrastructure.models.order_model import OrderStatusEnum
                order_repo.update_status(shipping.order_id, OrderStatusEnum.DELIVERED)
        
        return jsonify({'message': 'Tracking updated'}), 200

@app.route('/api/tracking/my-orders', methods=['GET'])
def get_my_tracking():
    """Get tracking for all user's active orders"""
    user_id = request.headers.get('X-User-ID')
    if not user_id:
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
                    user_id = data.get('user', {}).get('id')
            except:
                pass
    
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        order_repo = OrderRepository(db)
        from infrastructure.models.order_model import OrderStatusEnum
        
        # Get active orders
        orders = order_repo.find_by_user_id(user_id)
        active_orders = [
            o for o in orders 
            if o.status not in [OrderStatusEnum.DELIVERED, OrderStatusEnum.CANCELLED]
        ]
        
        tracking_list = []
        for order in active_orders:
            tracking = {
                'order_number': order.order_number,
                'status': order.status.value if order.status else None,
                'created_at': order.created_at.isoformat() if order.created_at else None,
                'items_count': len(order.items) if order.items else 0,
                'total_amount': order.total_amount
            }
            
            if order.shipping:
                tracking['tracking_number'] = order.shipping.tracking_number
                tracking['carrier'] = order.shipping.carrier
                tracking['estimated_delivery'] = order.shipping.estimated_delivery.isoformat() if order.shipping.estimated_delivery else None
            
            tracking_list.append(tracking)
        
        return jsonify({
            'active_orders': len(active_orders),
            'tracking': tracking_list
        }), 200