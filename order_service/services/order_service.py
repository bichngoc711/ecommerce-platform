from typing import Optional, List, Dict, Any
from datetime import datetime
import requests
import os

from infrastructure.database import get_db
from infrastructure.repositories.order_repository import OrderRepository
from infrastructure.repositories.shipping_repository import ShippingRepository
from infrastructure.models.order_model import OrderStatusEnum
from infrastructure.models.shipping_model import ShippingStatusEnum
from domain.order import Order, OrderStatus

CART_SERVICE_URL = os.getenv('CART_SERVICE_URL', 'http://cart_service:8004')
INVENTORY_SERVICE_URL = os.getenv('INVENTORY_SERVICE_URL', 'http://inventory_service:8007')
PAYMENT_SERVICE_URL = os.getenv('PAYMENT_SERVICE_URL', 'http://payment_service:8006')
NOTIFICATION_SERVICE_URL = os.getenv('NOTIFICATION_SERVICE_URL', 'http://notification_service:8008')

class OrderService:
    
    @staticmethod
    def validate_order_data(user_id: str, shipping_info: dict, payment_method: str) -> tuple:
        """Validate order data before creation"""
        if not user_id:
            return False, "User ID required"
        
        required_shipping = ['recipient_name', 'phone', 'address_line1', 'city', 'state', 'country', 'postal_code']
        for field in required_shipping:
            if field not in shipping_info:
                return False, f"Missing shipping field: {field}"
        
        if not payment_method:
            return False, "Payment method required"
        
        return True, "Valid"
    
    @staticmethod
    def process_order(order_id: str) -> bool:
        """Process order after payment confirmation"""
        with get_db() as db:
            order_repo = OrderRepository(db)
            order = order_repo.find_by_id(order_id)
            
            if not order:
                return False
            
            if order.status != OrderStatusEnum.CONFIRMED:
                return False
            
            # Update to processing
            order_repo.update_status(order_id, OrderStatusEnum.PROCESSING)
            
            # Send notification
            try:
                requests.post(
                    f"{NOTIFICATION_SERVICE_URL}/api/notifications",
                    json={
                        'user_id': order.user_id,
                        'type': 'order_processing',
                        'title': 'Order Processing',
                        'message': f'Your order #{order.order_number} is being processed.',
                        'data': {'order_id': order.id, 'order_number': order.order_number}
                    },
                    timeout=5
                )
            except:
                pass
            
            return True
    
    @staticmethod
    def ship_order(order_id: str, tracking_number: str, carrier: str) -> bool:
        """Mark order as shipped"""
        with get_db() as db:
            order_repo = OrderRepository(db)
            shipping_repo = ShippingRepository(db)
            
            order = order_repo.find_by_id(order_id)
            if not order:
                return False
            
            shipping = shipping_repo.find_by_order_id(order_id)
            if not shipping:
                return False
            
            # Update shipping
            shipping_repo.update_tracking(shipping.id, tracking_number, carrier)
            
            # Update order status
            order_repo.update_status(order_id, OrderStatusEnum.SHIPPED)
            
            # Send notification
            try:
                requests.post(
                    f"{NOTIFICATION_SERVICE_URL}/api/notifications",
                    json={
                        'user_id': order.user_id,
                        'type': 'order_shipped',
                        'title': 'Order Shipped',
                        'message': f'Your order #{order.order_number} has been shipped via {carrier}.',
                        'data': {
                            'order_id': order.id,
                            'order_number': order.order_number,
                            'tracking_number': tracking_number,
                            'carrier': carrier
                        }
                    },
                    timeout=5
                )
            except:
                pass
            
            return True
    
    @staticmethod
    def complete_order(order_id: str) -> bool:
        """Mark order as delivered"""
        with get_db() as db:
            order_repo = OrderRepository(db)
            shipping_repo = ShippingRepository(db)
            
            order = order_repo.find_by_id(order_id)
            if not order:
                return False
            
            shipping = shipping_repo.find_by_order_id(order_id)
            if shipping:
                shipping_repo.update_status(shipping.id, ShippingStatusEnum.DELIVERED)
            
            order_repo.update_status(order_id, OrderStatusEnum.DELIVERED)
            
            # Send notification
            try:
                requests.post(
                    f"{NOTIFICATION_SERVICE_URL}/api/notifications",
                    json={
                        'user_id': order.user_id,
                        'type': 'order_delivered',
                        'title': 'Order Delivered',
                        'message': f'Your order #{order.order_number} has been delivered. Enjoy!',
                        'data': {'order_id': order.id, 'order_number': order.order_number}
                    },
                    timeout=5
                )
            except:
                pass
            
            return True
    
    @staticmethod
    def cancel_order(order_id: str, reason: str = "") -> bool:
        """Cancel order and handle refunds"""
        with get_db() as db:
            order_repo = OrderRepository(db)
            order = order_repo.find_by_id(order_id)
            
            if not order:
                return False
            
            if not OrderStatus.can_transition(
                OrderStatus(order.status.value), 
                OrderStatus.CANCELLED
            ):
                return False
            
            # Cancel order
            order_repo.cancel_order(order_id, reason)
            
            # Release inventory
            try:
                requests.post(
                    f"{INVENTORY_SERVICE_URL}/api/inventory/internal/reserve/release",
                    json={'order_id': order_id},
                    timeout=5
                )
            except:
                pass
            
            # Process refund if payment was made
            if order.payment_id and order.payment_status == 'completed':
                try:
                    requests.post(
                        f"{PAYMENT_SERVICE_URL}/api/payments/refund",
                        json={
                            'payment_id': order.payment_id,
                            'amount': order.total_amount,
                            'reason': reason or 'Order cancelled'
                        },
                        timeout=10
                    )
                except:
                    pass
            
            # Send notification
            try:
                requests.post(
                    f"{NOTIFICATION_SERVICE_URL}/api/notifications",
                    json={
                        'user_id': order.user_id,
                        'type': 'order_cancelled',
                        'title': 'Order Cancelled',
                        'message': f'Your order #{order.order_number} has been cancelled.',
                        'data': {'order_id': order.id, 'order_number': order.order_number, 'reason': reason}
                    },
                    timeout=5
                )
            except:
                pass
            
            return True
    
    @staticmethod
    def get_order_summary(order_id: str) -> Optional[Dict]:
        """Get order summary for display"""
        with get_db() as db:
            order_repo = OrderRepository(db)
            order = order_repo.find_with_details(order_id)
            
            if not order:
                return None
            
            return {
                'order_number': order.order_number,
                'status': order.status.value if order.status else None,
                'total_amount': order.total_amount,
                'items_count': len(order.items) if order.items else 0,
                'created_at': order.created_at.isoformat() if order.created_at else None,
                'payment_status': order.payment_status
            }