from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
import uuid

from infrastructure.models.cart_model import CartModel
from infrastructure.models.cart_item_model import CartItemModel
from infrastructure.repositories.base_repository import BaseRepository
from domain.cart import Cart
from domain.cart_item import CartItem

class CartRepository(BaseRepository[CartModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, CartModel)
    
    def find_by_user_id(self, user_id: str) -> Optional[CartModel]:
        """Find cart by user ID with items loaded"""
        return self.db.query(CartModel)\
            .options(joinedload(CartModel.items))\
            .filter(CartModel.user_id == user_id)\
            .first()
    
    def find_by_user_id_with_items(self, user_id: str) -> Optional[CartModel]:
        """Find cart by user ID with items eagerly loaded"""
        return self.db.query(CartModel)\
            .options(joinedload(CartModel.items))\
            .filter(CartModel.user_id == user_id)\
            .first()
    
    def find_all_active_carts(self, minutes_inactive: int = 30) -> List[CartModel]:
        """Find all carts updated recently"""
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(minutes=minutes_inactive)
        return self.db.query(CartModel)\
            .options(joinedload(CartModel.items))\
            .filter(CartModel.updated_at >= cutoff)\
            .all()
    
    def find_abandoned_carts(self, hours: int = 24) -> List[CartModel]:
        """Find abandoned carts (not updated for X hours)"""
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(hours=hours)
        return self.db.query(CartModel)\
            .options(joinedload(CartModel.items))\
            .filter(and_(
                CartModel.updated_at <= cutoff,
                CartModel.items.any()
            ))\
            .all()
    
    def get_or_create_cart(self, user_id: str) -> CartModel:
        """Get existing cart or create new one"""
        cart = self.find_by_user_id(user_id)
        if not cart:
            cart = CartModel(
                id=str(uuid.uuid4()),
                user_id=user_id
            )
            self.save(cart)
            # Refresh to load relationships
            self.db.refresh(cart)
        return cart
    
    def create_cart(self, user_id: str) -> CartModel:
        """Create new cart"""
        cart = CartModel(
            id=str(uuid.uuid4()),
            user_id=user_id
        )
        self.save(cart)
        return cart
    
    def add_item(self, user_id: str, product_id: str, variant_id: Optional[str],
                 name: str, quantity: int, unit_price: float, 
                 image_url: Optional[str] = None, attributes: dict = None) -> Optional[CartModel]:
        """Add item to cart"""
        cart = self.get_or_create_cart(user_id)
        
        if not cart:
            return None
        
        # Check if item already exists
        existing_item = None
        for item in cart.items:
            if item.product_id == product_id:
                if variant_id:
                    if item.variant_id == variant_id:
                        existing_item = item
                        break
                else:
                    existing_item = item
                    break
        
        if existing_item:
            existing_item.quantity += quantity
            existing_item.total_price = existing_item.unit_price * existing_item.quantity
            existing_item.updated_at = datetime.now()
        else:
            new_item = CartItemModel(
                id=str(uuid.uuid4()),
                cart_id=cart.id,
                product_id=product_id,
                variant_id=variant_id,
                name=name,
                quantity=quantity,
                unit_price=unit_price,
                total_price=unit_price * quantity,
                image_url=image_url,
                attributes=attributes or {}
            )
            self.db.add(new_item)
            cart.items.append(new_item)
        
        cart.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(cart)
        return cart
    
    def update_item_quantity(self, user_id: str, product_id: str, 
                             quantity: int, variant_id: Optional[str] = None) -> Optional[CartModel]:
        """Update item quantity"""
        cart = self.find_by_user_id(user_id)
        if not cart:
            return None
        
        item_found = False
        for item in cart.items:
            if item.product_id == product_id:
                if variant_id:
                    if item.variant_id == variant_id:
                        item_found = True
                        break
                else:
                    item_found = True
                    break
        
        if not item_found:
            return None
        
        if quantity <= 0:
            self.db.delete(item)
        else:
            item.quantity = quantity
            item.total_price = item.unit_price * quantity
            item.updated_at = datetime.now()
        
        cart.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(cart)
        return cart
    
    def remove_item(self, user_id: str, product_id: str, 
                    variant_id: Optional[str] = None) -> Optional[CartModel]:
        """Remove item from cart"""
        cart = self.find_by_user_id(user_id)
        if not cart:
            return None
        
        item_to_delete = None
        for item in cart.items:
            if item.product_id == product_id:
                if variant_id:
                    if item.variant_id == variant_id:
                        item_to_delete = item
                        break
                else:
                    item_to_delete = item
                    break
        
        if item_to_delete:
            self.db.delete(item_to_delete)
            cart.updated_at = datetime.now()
            self.db.flush()
            self.db.refresh(cart)
            return cart
        
        return None
    
    def remove_items_batch(self, user_id: str, items: List[dict]) -> Optional[CartModel]:
        """Remove multiple items from cart"""
        cart = self.find_by_user_id(user_id)
        if not cart:
            return None
        
        for item_data in items:
            product_id = item_data.get('product_id')
            variant_id = item_data.get('variant_id')
            
            for item in cart.items[:]:  # Iterate over copy
                if item.product_id == product_id:
                    if variant_id:
                        if item.variant_id == variant_id:
                            self.db.delete(item)
                            break
                    else:
                        self.db.delete(item)
                        break
        
        cart.updated_at = datetime.now()
        self.db.flush()
        self.db.refresh(cart)
        return cart
    
    def clear_cart(self, user_id: str) -> bool:
        """Clear all items from cart"""
        cart = self.find_by_user_id(user_id)
        if cart:
            for item in cart.items:
                self.db.delete(item)
            cart.items.clear()
            cart.coupon_code = None
            cart.discount_amount = 0.0
            cart.updated_at = datetime.now()
            self.db.flush()
            return True
        return False
    
    def apply_coupon(self, user_id: str, coupon_code: str, discount_amount: float) -> Optional[CartModel]:
        """Apply coupon to cart"""
        cart = self.find_by_user_id(user_id)
        if cart:
            cart.coupon_code = coupon_code
            cart.discount_amount = discount_amount
            cart.updated_at = datetime.now()
            self.db.flush()
            self.db.refresh(cart)
        return cart
    
    def remove_coupon(self, user_id: str) -> Optional[CartModel]:
        """Remove coupon from cart"""
        cart = self.find_by_user_id(user_id)
        if cart:
            cart.coupon_code = None
            cart.discount_amount = 0.0
            cart.updated_at = datetime.now()
            self.db.flush()
            self.db.refresh(cart)
        return cart
    
    def get_cart_summary(self, user_id: str) -> dict:
        """Get cart summary"""
        cart = self.find_by_user_id(user_id)
        if not cart:
            return {
                'total_items': 0,
                'subtotal': 0.0,
                'discount': 0.0,
                'total': 0.0,
                'is_empty': True
            }
        
        total_items = sum(item.quantity for item in cart.items)
        subtotal = sum(item.total_price for item in cart.items)
        total = max(0.0, subtotal - cart.discount_amount)
        
        return {
            'total_items': total_items,
            'subtotal': round(subtotal, 2),
            'discount': round(cart.discount_amount, 2),
            'total': round(total, 2),
            'is_empty': len(cart.items) == 0
        }
    
    def get_cart_total(self, user_id: str) -> float:
        """Get cart total amount"""
        summary = self.get_cart_summary(user_id)
        return summary['total']
    
    def get_cart_items_count(self, user_id: str) -> int:
        """Get total items count in cart"""
        cart = self.find_by_user_id(user_id)
        if not cart:
            return 0
        return sum(item.quantity for item in cart.items)
    
    def merge_carts(self, source_user_id: str, target_user_id: str) -> Optional[CartModel]:
        """Merge source cart into target cart"""
        source_cart = self.find_by_user_id(source_user_id)
        target_cart = self.get_or_create_cart(target_user_id)
        
        if not source_cart or not source_cart.items:
            return target_cart
        
        for source_item in source_cart.items:
            # Check if item exists in target cart
            existing_item = None
            for target_item in target_cart.items:
                if target_item.product_id == source_item.product_id:
                    if source_item.variant_id:
                        if target_item.variant_id == source_item.variant_id:
                            existing_item = target_item
                            break
                    else:
                        existing_item = target_item
                        break
            
            if existing_item:
                existing_item.quantity += source_item.quantity
                existing_item.total_price = existing_item.unit_price * existing_item.quantity
                existing_item.updated_at = datetime.now()
            else:
                new_item = CartItemModel(
                    id=str(uuid.uuid4()),
                    cart_id=target_cart.id,
                    product_id=source_item.product_id,
                    variant_id=source_item.variant_id,
                    name=source_item.name,
                    quantity=source_item.quantity,
                    unit_price=source_item.unit_price,
                    total_price=source_item.total_price,
                    image_url=source_item.image_url,
                    attributes=source_item.attributes
                )
                self.db.add(new_item)
        
        # Apply coupon from source if better
        if source_cart.coupon_code and source_cart.discount_amount > target_cart.discount_amount:
            target_cart.coupon_code = source_cart.coupon_code
            target_cart.discount_amount = source_cart.discount_amount
        
        target_cart.updated_at = datetime.now()
        
        # Delete source cart
        self.delete(source_cart.id)
        
        self.db.flush()
        self.db.refresh(target_cart)
        return target_cart
    
    def delete_cart(self, user_id: str) -> bool:
        """Delete cart by user ID"""
        cart = self.find_by_user_id(user_id)
        if cart:
            return self.delete(cart.id)
        return False
    
    def delete_expired_carts(self, days: int = 30) -> int:
        """Delete carts not updated for X days"""
        from datetime import timedelta
        cutoff = datetime.now() - timedelta(days=days)
        result = self.db.query(CartModel)\
            .filter(CartModel.updated_at <= cutoff)\
            .delete()
        self.db.flush()
        return result
    
    def to_domain(self, model: CartModel) -> Cart:
        """Convert model to domain entity"""
        items = {}
        for item in model.items:
            cart_item = CartItem(
                product_id=item.product_id,
                variant_id=item.variant_id,
                name=item.name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                total_price=item.total_price,
                image_url=item.image_url,
                attributes=item.attributes or {},
                added_at=item.created_at,
                updated_at=item.updated_at
            )
            key = f"{item.product_id}:{item.variant_id}" if item.variant_id else item.product_id
            items[key] = cart_item
        
        return Cart(
            user_id=model.user_id,
            items=items,
            coupon_code=model.coupon_code,
            discount_amount=model.discount_amount,
            created_at=model.created_at,
            updated_at=model.updated_at
        )