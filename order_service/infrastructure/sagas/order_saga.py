from enum import Enum
from typing import Dict, Any, List
import requests
import os
import uuid
from datetime import datetime

INVENTORY_SERVICE_URL = os.getenv('INVENTORY_SERVICE_URL', 'http://inventory_service:8007')
PAYMENT_SERVICE_URL = os.getenv('PAYMENT_SERVICE_URL', 'http://payment_service:8006')
CART_SERVICE_URL = os.getenv('CART_SERVICE_URL', 'http://cart_service:8004')

class SagaStatus(Enum):
    STARTED = "started"
    INVENTORY_RESERVED = "inventory_reserved"
    PAYMENT_PROCESSED = "payment_processed"
    ORDER_CREATED = "order_created"
    COMPLETED = "completed"
    FAILED = "failed"
    COMPENSATING = "compensating"

class OrderSaga:
    """Saga pattern for distributed order creation transaction"""
    
    def __init__(self):
        self.id = str(uuid.uuid4())
        self.status = SagaStatus.STARTED
        self.steps_completed: List[str] = []
        self.data: Dict[str, Any] = {}
        self.errors: List[str] = []
        self.created_at = datetime.now()
    
    def execute(self, user_id: str, items: List[Dict], 
                shipping_info: Dict, payment_method: str) -> Dict:
        """Execute order creation saga"""
        try:
            # Step 1: Reserve Inventory
            self._reserve_inventory(items)
            self.status = SagaStatus.INVENTORY_RESERVED
            self.steps_completed.append('inventory_reserved')
            
            # Step 2: Process Payment
            payment_result = self._process_payment(user_id, items, payment_method)
            self.data['payment_id'] = payment_result['payment_id']
            self.status = SagaStatus.PAYMENT_PROCESSED
            self.steps_completed.append('payment_processed')
            
            # Step 3: Create Order
            order_result = self._create_order(user_id, items, shipping_info)
            self.data['order_id'] = order_result['order_id']
            self.data['order_number'] = order_result['order_number']
            self.status = SagaStatus.ORDER_CREATED
            self.steps_completed.append('order_created')
            
            # Step 4: Clear Cart
            self._clear_cart(user_id)
            
            self.status = SagaStatus.COMPLETED
            
            return {
                'success': True,
                'saga_id': self.id,
                'order_id': self.data['order_id'],
                'order_number': self.data['order_number'],
                'payment_id': self.data['payment_id']
            }
            
        except Exception as e:
            self.errors.append(str(e))
            self.compensate()
            
            return {
                'success': False,
                'saga_id': self.id,
                'error': str(e),
                'compensated_steps': self.steps_completed
            }
    
    def _reserve_inventory(self, items: List[Dict]):
        """Step 1: Reserve inventory"""
        response = requests.post(
            f"{INVENTORY_SERVICE_URL}/api/inventory/internal/reserve",
            json={
                'order_id': f"saga_{self.id}",
                'items': [
                    {
                        'product_id': item['product_id'],
                        'variant_id': item.get('variant_id'),
                        'quantity': item['quantity']
                    }
                    for item in items
                ]
            },
            timeout=10
        )
        
        if response.status_code != 200:
            raise Exception(f"Inventory reservation failed: {response.text}")
        
        result = response.json()
        self.data['reservation_ids'] = [r['id'] for r in result.get('reservations', [])]
    
    def _process_payment(self, user_id: str, items: List[Dict], payment_method: str) -> Dict:
        """Step 2: Process payment"""
        total_amount = sum(item['unit_price'] * item['quantity'] for item in items)
        
        response = requests.post(
            f"{PAYMENT_SERVICE_URL}/api/payments/process",
            json={
                'user_id': user_id,
                'amount': total_amount,
                'currency': 'USD',
                'payment_method': payment_method,
                'description': f"Order payment for user {user_id}"
            },
            timeout=30
        )
        
        if response.status_code not in [200, 201]:
            raise Exception(f"Payment failed: {response.text}")
        
        return response.json()
    
    def _create_order(self, user_id: str, items: List[Dict], shipping_info: Dict) -> Dict:
        """Step 3: Create order"""
        from infrastructure.database import get_db
        from infrastructure.repositories.order_repository import OrderRepository
        
        with get_db() as db:
            repo = OrderRepository(db)
            order = repo.create_order(
                user_id=user_id,
                items=items,
                shipping_info=shipping_info,
                discount_amount=0,
                shipping_fee=0,
                tax_amount=0
            )
            
            return {
                'order_id': order.id,
                'order_number': order.order_number
            }
    
    def _clear_cart(self, user_id: str):
        """Step 4: Clear cart"""
        try:
            requests.post(
                f"{CART_SERVICE_URL}/api/cart/clear",
                headers={'X-User-ID': user_id},
                timeout=5
            )
        except:
            pass  # Non-critical step
    
    def compensate(self):
        """Compensate (rollback) completed steps"""
        self.status = SagaStatus.COMPENSATING
        
        # Compensate in reverse order
        if 'order_created' in self.steps_completed:
            self._compensate_order()
        
        if 'payment_processed' in self.steps_completed:
            self._compensate_payment()
        
        if 'inventory_reserved' in self.steps_completed:
            self._compensate_inventory()
        
        self.status = SagaStatus.FAILED
    
    def _compensate_order(self):
        """Cancel created order"""
        if 'order_id' in self.data:
            from infrastructure.database import get_db
            from infrastructure.repositories.order_repository import OrderRepository
            
            with get_db() as db:
                repo = OrderRepository(db)
                repo.cancel_order(self.data['order_id'], "Saga compensation")
    
    def _compensate_payment(self):
        """Refund payment"""
        if 'payment_id' in self.data:
            try:
                requests.post(
                    f"{PAYMENT_SERVICE_URL}/api/payments/refund",
                    json={
                        'payment_id': self.data['payment_id'],
                        'reason': 'Order creation failed'
                    },
                    timeout=10
                )
            except:
                pass
    
    def _compensate_inventory(self):
        """Release reserved inventory"""
        if 'reservation_ids' in self.data:
            for reservation_id in self.data['reservation_ids']:
                try:
                    requests.post(
                        f"{INVENTORY_SERVICE_URL}/api/inventory/internal/reserve/{reservation_id}/release",
                        timeout=5
                    )
                except:
                    pass
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'status': self.status.value,
            'steps_completed': self.steps_completed,
            'errors': self.errors,
            'created_at': self.created_at.isoformat()
        }