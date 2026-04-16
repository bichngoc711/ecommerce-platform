from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
import uuid

from infrastructure.models.order_model import OrderModel, OrderStatusEnum
from infrastructure.models.order_item_model import OrderItemModel
from infrastructure.models.shipping_model import ShippingModel
from infrastructure.repositories.base_repository import BaseRepository
from domain.order import Order, OrderStatus
from domain.order_item import OrderItem

class OrderRepository(BaseRepository[OrderModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, OrderModel)
    
    def find_by_order_number(self, order_number: str) -> Optional[OrderModel]:
        return self.db.query(OrderModel)\
            .options(joinedload(OrderModel.items), joinedload(OrderModel.shipping))\
            .filter(OrderModel.order_number == order_number)\
            .first()
    
    def find_by_user_id(self, user_id: str, skip: int = 0, limit: int = 20) -> List[OrderModel]:
        return self.db.query(OrderModel)\
            .options(joinedload(OrderModel.items), joinedload(OrderModel.shipping))\
            .filter(OrderModel.user_id == user_id)\
            .order_by(OrderModel.created_at.desc())\
            .offset(skip).limit(limit)\
            .all()
    
    def find_by_status(self, status: OrderStatusEnum, skip: int = 0, limit: int = 20) -> List[OrderModel]:
        return self.db.query(OrderModel)\
            .options(joinedload(OrderModel.items), joinedload(OrderModel.shipping))\
            .filter(OrderModel.status == status)\
            .order_by(OrderModel.created_at.asc())\
            .offset(skip).limit(limit)\
            .all()
    
    def find_pending_orders(self) -> List[OrderModel]:
        return self.db.query(OrderModel)\
            .options(joinedload(OrderModel.items), joinedload(OrderModel.shipping))\
            .filter(OrderModel.status.in_([OrderStatusEnum.PENDING, OrderStatusEnum.CONFIRMED]))\
            .order_by(OrderModel.created_at.asc())\
            .all()
    
    def find_by_date_range(self, start_date: datetime, end_date: datetime) -> List[OrderModel]:
        return self.db.query(OrderModel)\
            .filter(and_(
                OrderModel.created_at >= start_date,
                OrderModel.created_at <= end_date
            ))\
            .order_by(OrderModel.created_at.desc())\
            .all()
    
    def find_with_details(self, order_id: str) -> Optional[OrderModel]:
        return self.db.query(OrderModel)\
            .options(joinedload(OrderModel.items), joinedload(OrderModel.shipping))\
            .filter(OrderModel.id == order_id)\
            .first()
    
    def create_order(self, user_id: str, items: List[dict], shipping_info: dict,
                     discount_amount: float = 0.0, shipping_fee: float = 0.0,
                     tax_amount: float = 0.0) -> Optional[OrderModel]:
        """Create new order"""
        order = OrderModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            order_number=self._generate_order_number(),
            discount_amount=discount_amount,
            shipping_fee=shipping_fee,
            tax_amount=tax_amount
        )
        
        # Create order items
        subtotal = 0.0
        for item_data in items:
            total_price = item_data['unit_price'] * item_data['quantity']
            subtotal += total_price
            
            order_item = OrderItemModel(
                id=str(uuid.uuid4()),
                order_id=order.id,
                product_id=item_data['product_id'],
                variant_id=item_data.get('variant_id'),
                name=item_data['name'],
                sku=item_data.get('sku', f"SKU-{item_data['product_id']}"),
                quantity=item_data['quantity'],
                unit_price=item_data['unit_price'],
                total_price=total_price,
                attributes=item_data.get('attributes', {})
            )
            order.items.append(order_item)
        
        order.subtotal = subtotal
        order.total_amount = subtotal - discount_amount + shipping_fee + tax_amount
        
        # Create shipping info
        shipping = ShippingModel(
            id=str(uuid.uuid4()),
            order_id=order.id,
            recipient_name=shipping_info['recipient_name'],
            phone=shipping_info['phone'],
            email=shipping_info.get('email'),
            address_line1=shipping_info['address_line1'],
            address_line2=shipping_info.get('address_line2'),
            city=shipping_info['city'],
            state=shipping_info['state'],
            country=shipping_info['country'],
            postal_code=shipping_info['postal_code'],
            shipping_method=shipping_info.get('shipping_method', 'standard')
        )
        order.shipping = shipping
        
        self.save(order)
        self.db.refresh(order)
        return order
    
    def _generate_order_number(self) -> str:
        """Generate unique order number"""
        import random
        date_str = datetime.now().strftime('%Y%m%d')
        random_str = ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=6))
        return f"ORD-{date_str}-{random_str}"
    
    def update_status(self, order_id: str, status: OrderStatusEnum) -> Optional[OrderModel]:
        order = self.find_by_id(order_id)
        if not order:
            return None
        
        order.status = status
        now = datetime.now()
        
        if status == OrderStatusEnum.CONFIRMED:
            order.confirmed_at = now
        elif status == OrderStatusEnum.SHIPPED:
            order.shipped_at = now
        elif status == OrderStatusEnum.DELIVERED:
            order.delivered_at = now
        elif status == OrderStatusEnum.CANCELLED:
            order.cancelled_at = now
        
        order.updated_at = now
        self.db.flush()
        return order
    
    def cancel_order(self, order_id: str, reason: str = "") -> Optional[OrderModel]:
        order = self.find_by_id(order_id)
        if not order:
            return None
        
        if order.status in [OrderStatusEnum.DELIVERED, OrderStatusEnum.CANCELLED]:
            return None
        
        order.status = OrderStatusEnum.CANCELLED
        order.cancelled_at = datetime.now()
        order.updated_at = datetime.now()
        if reason:
            order.notes = f"Cancelled: {reason}"
        
        self.db.flush()
        return order
    
    def get_order_statistics(self, user_id: Optional[str] = None) -> dict:
        query = self.db.query(OrderModel)
        if user_id:
            query = query.filter(OrderModel.user_id == user_id)
        
        total_orders = query.count()
        total_amount = query.with_entities(func.sum(OrderModel.total_amount)).scalar() or 0.0
        
        status_counts = {}
        for status in OrderStatusEnum:
            count = query.filter(OrderModel.status == status).count()
            status_counts[status.value] = count
        
        return {
            'total_orders': total_orders,
            'total_amount': round(total_amount, 2),
            'status_counts': status_counts
        }
    
    def get_recent_orders(self, days: int = 7) -> List[OrderModel]:
        cutoff = datetime.now() - timedelta(days=days)
        return self.db.query(OrderModel)\
            .options(joinedload(OrderModel.items))\
            .filter(OrderModel.created_at >= cutoff)\
            .order_by(OrderModel.created_at.desc())\
            .all()
    
    def to_domain(self, model: OrderModel) -> Order:
        items = []
        for item in model.items:
            order_item = OrderItem(
                id=item.id,
                order_id=item.order_id,
                product_id=item.product_id,
                variant_id=item.variant_id,
                name=item.name,
                sku=item.sku,
                quantity=item.quantity,
                unit_price=item.unit_price,
                total_price=item.total_price,
                discount_amount=item.discount_amount,
                attributes=item.attributes or {}
            )
            items.append(order_item)
        
        from domain.shipping import ShippingInfo, ShippingStatus
        shipping = None
        if model.shipping:
            shipping = ShippingInfo(
                id=model.shipping.id,
                order_id=model.shipping.order_id,
                recipient_name=model.shipping.recipient_name,
                phone=model.shipping.phone,
                email=model.shipping.email,
                address_line1=model.shipping.address_line1,
                address_line2=model.shipping.address_line2,
                city=model.shipping.city,
                state=model.shipping.state,
                country=model.shipping.country,
                postal_code=model.shipping.postal_code,
                carrier=model.shipping.carrier,
                tracking_number=model.shipping.tracking_number,
                shipping_method=model.shipping.shipping_method,
                estimated_delivery=model.shipping.estimated_delivery,
                status=ShippingStatus(model.shipping.status.value) if model.shipping.status else ShippingStatus.PENDING,
                created_at=model.shipping.created_at,
                updated_at=model.shipping.updated_at,
                shipped_at=model.shipping.shipped_at,
                delivered_at=model.shipping.delivered_at
            )
        
        return Order(
            id=model.id,
            user_id=model.user_id,
            order_number=model.order_number,
            items=items,
            subtotal=model.subtotal,
            discount_amount=model.discount_amount,
            shipping_fee=model.shipping_fee,
            tax_amount=model.tax_amount,
            total_amount=model.total_amount,
            status=OrderStatus(model.status.value) if model.status else OrderStatus.PENDING,
            shipping_info=shipping,
            payment_id=model.payment_id,
            payment_status=model.payment_status,
            notes=model.notes,
            created_at=model.created_at,
            updated_at=model.updated_at,
            confirmed_at=model.confirmed_at,
            shipped_at=model.shipped_at,
            delivered_at=model.delivered_at,
            cancelled_at=model.cancelled_at
        )