from typing import Optional, List, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
import uuid

from infrastructure.models.coupon_model import CouponModel, DiscountTypeEnum
from infrastructure.repositories.base_repository import BaseRepository
from domain.coupon import Coupon, DiscountType

class CouponRepository(BaseRepository[CouponModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, CouponModel)
    
    def find_by_code(self, code: str) -> Optional[CouponModel]:
        """Find coupon by code (case-insensitive)"""
        return self.db.query(CouponModel)\
            .filter(CouponModel.code == code.upper())\
            .first()
    
    def find_by_codes(self, codes: List[str]) -> List[CouponModel]:
        """Find coupons by multiple codes"""
        upper_codes = [c.upper() for c in codes]
        return self.db.query(CouponModel)\
            .filter(CouponModel.code.in_(upper_codes))\
            .all()
    
    def find_active_coupons(self) -> List[CouponModel]:
        """Find all currently active coupons"""
        now = datetime.now()
        return self.db.query(CouponModel).filter(
            and_(
                CouponModel.is_active == True,
                or_(
                    CouponModel.valid_from == None,
                    CouponModel.valid_from <= now
                ),
                or_(
                    CouponModel.valid_until == None,
                    CouponModel.valid_until >= now
                ),
                or_(
                    CouponModel.usage_limit == None,
                    CouponModel.used_count < CouponModel.usage_limit
                )
            )
        ).all()
    
    def find_expired_coupons(self) -> List[CouponModel]:
        """Find expired coupons"""
        now = datetime.now()
        return self.db.query(CouponModel).filter(
            and_(
                CouponModel.valid_until != None,
                CouponModel.valid_until < now
            )
        ).all()
    
    def find_available_coupons(self, order_amount: float = 0.0) -> List[CouponModel]:
        """Find coupons available for given order amount"""
        now = datetime.now()
        return self.db.query(CouponModel).filter(
            and_(
                CouponModel.is_active == True,
                CouponModel.min_order_amount <= order_amount,
                or_(
                    CouponModel.valid_from == None,
                    CouponModel.valid_from <= now
                ),
                or_(
                    CouponModel.valid_until == None,
                    CouponModel.valid_until >= now
                ),
                or_(
                    CouponModel.usage_limit == None,
                    CouponModel.used_count < CouponModel.usage_limit
                )
            )
        ).all()
    
    def validate_coupon(self, code: str, order_amount: float) -> Tuple[bool, str, float]:
        """Validate coupon and return (is_valid, message, discount_amount)"""
        coupon = self.find_by_code(code)
        
        if not coupon:
            return False, "Invalid coupon code", 0.0
        
        if not coupon.is_active:
            return False, "Coupon is not active", 0.0
        
        now = datetime.now()
        if coupon.valid_from and now < coupon.valid_from:
            return False, f"Coupon valid from {coupon.valid_from.strftime('%Y-%m-%d')}", 0.0
        
        if coupon.valid_until and now > coupon.valid_until:
            return False, "Coupon has expired", 0.0
        
        if coupon.usage_limit and coupon.used_count >= coupon.usage_limit:
            return False, "Coupon usage limit reached", 0.0
        
        if order_amount < coupon.min_order_amount:
            return False, f"Minimum order amount of ${coupon.min_order_amount:.2f} required", 0.0
        
        # Calculate discount
        discount = self._calculate_discount(coupon, order_amount)
        
        return True, "Valid", discount
    
    def _calculate_discount(self, coupon: CouponModel, order_amount: float) -> float:
        """Calculate discount amount"""
        if coupon.discount_type == DiscountTypeEnum.PERCENTAGE:
            discount = order_amount * (coupon.discount_value / 100)
            if coupon.max_discount_amount:
                discount = min(discount, coupon.max_discount_amount)
        else:
            discount = coupon.discount_value
        
        return min(discount, order_amount)
    
    def calculate_discount(self, code: str, order_amount: float) -> Optional[float]:
        """Calculate discount amount for coupon"""
        is_valid, _, discount = self.validate_coupon(code, order_amount)
        return discount if is_valid else None
    
    def increment_usage(self, code: str) -> bool:
        """Increment coupon usage count"""
        coupon = self.find_by_code(code)
        if coupon:
            coupon.used_count += 1
            if coupon.usage_limit and coupon.used_count >= coupon.usage_limit:
                coupon.is_active = False
            coupon.updated_at = datetime.now()
            self.db.flush()
            return True
        return False
    
    def decrement_usage(self, code: str) -> bool:
        """Decrement coupon usage count (for order cancellation)"""
        coupon = self.find_by_code(code)
        if coupon and coupon.used_count > 0:
            coupon.used_count -= 1
            coupon.updated_at = datetime.now()
            self.db.flush()
            return True
        return False
    
    def create_coupon(self, code: str, discount_type: str, discount_value: float,
                      min_order_amount: float = 0.0, max_discount_amount: Optional[float] = None,
                      valid_from: Optional[datetime] = None, valid_until: Optional[datetime] = None,
                      usage_limit: Optional[int] = None) -> Optional[CouponModel]:
        """Create new coupon"""
        # Check if code already exists
        existing = self.find_by_code(code)
        if existing:
            return None
        
        try:
            discount_type_enum = DiscountTypeEnum(discount_type.lower())
        except ValueError:
            return None
        
        coupon = CouponModel(
            id=str(uuid.uuid4()),
            code=code.upper(),
            discount_type=discount_type_enum,
            discount_value=discount_value,
            min_order_amount=min_order_amount,
            max_discount_amount=max_discount_amount,
            valid_from=valid_from,
            valid_until=valid_until,
            usage_limit=usage_limit
        )
        
        self.save(coupon)
        return coupon
    
    def update_coupon(self, coupon_id: str, **kwargs) -> Optional[CouponModel]:
        """Update coupon"""
        coupon = self.find_by_id(coupon_id)
        if not coupon:
            return None
        
        allowed_fields = ['discount_value', 'min_order_amount', 'max_discount_amount',
                         'valid_from', 'valid_until', 'usage_limit', 'is_active']
        
        for key, value in kwargs.items():
            if key in allowed_fields and hasattr(coupon, key):
                setattr(coupon, key, value)
        
        coupon.updated_at = datetime.now()
        self.db.flush()
        return coupon
    
    def activate_coupon(self, code: str) -> bool:
        """Activate coupon"""
        coupon = self.find_by_code(code)
        if coupon:
            coupon.is_active = True
            coupon.updated_at = datetime.now()
            self.db.flush()
            return True
        return False
    
    def deactivate_coupon(self, code: str) -> bool:
        """Deactivate coupon"""
        coupon = self.find_by_code(code)
        if coupon:
            coupon.is_active = False
            coupon.updated_at = datetime.now()
            self.db.flush()
            return True
        return False
    
    def delete_coupon(self, code: str) -> bool:
        """Delete coupon by code"""
        coupon = self.find_by_code(code)
        if coupon:
            return self.delete(coupon.id)
        return False
    
    def get_coupon_stats(self, code: str) -> Optional[dict]:
        """Get coupon usage statistics"""
        coupon = self.find_by_code(code)
        if not coupon:
            return None
        
        remaining = None
        if coupon.usage_limit:
            remaining = coupon.usage_limit - coupon.used_count
        
        return {
            'code': coupon.code,
            'used_count': coupon.used_count,
            'usage_limit': coupon.usage_limit,
            'remaining': remaining,
            'is_active': coupon.is_active,
            'valid_until': coupon.valid_until.isoformat() if coupon.valid_until else None
        }
    
    def get_best_coupon(self, order_amount: float) -> Optional[Tuple[CouponModel, float]]:
        """Get best coupon for given order amount"""
        coupons = self.find_available_coupons(order_amount)
        
        if not coupons:
            return None
        
        best_coupon = None
        best_discount = 0.0
        
        for coupon in coupons:
            discount = self._calculate_discount(coupon, order_amount)
            if discount > best_discount:
                best_discount = discount
                best_coupon = coupon
        
        return (best_coupon, best_discount) if best_coupon else None
    
    def bulk_create_coupons(self, coupons_data: List[dict]) -> List[CouponModel]:
        """Bulk create coupons"""
        coupons = []
        for data in coupons_data:
            try:
                discount_type = DiscountTypeEnum(data['discount_type'].lower())
            except ValueError:
                continue
            
            existing = self.find_by_code(data['code'])
            if existing:
                continue
            
            coupon = CouponModel(
                id=str(uuid.uuid4()),
                code=data['code'].upper(),
                discount_type=discount_type,
                discount_value=data['discount_value'],
                min_order_amount=data.get('min_order_amount', 0.0),
                max_discount_amount=data.get('max_discount_amount'),
                valid_from=data.get('valid_from'),
                valid_until=data.get('valid_until'),
                usage_limit=data.get('usage_limit')
            )
            coupons.append(coupon)
        
        if coupons:
            self.save_all(coupons)
        
        return coupons
    
    def to_domain(self, model: CouponModel) -> Coupon:
        """Convert model to domain entity"""
        return Coupon(
            code=model.code,
            discount_type=DiscountType(model.discount_type.value),
            discount_value=model.discount_value,
            min_order_amount=model.min_order_amount,
            max_discount_amount=model.max_discount_amount,
            valid_from=model.valid_from,
            valid_until=model.valid_until,
            usage_limit=model.usage_limit,
            used_count=model.used_count,
            is_active=model.is_active
        )
    
    def from_domain(self, entity: Coupon) -> CouponModel:
        """Convert domain entity to model"""
        return CouponModel(
            id=str(uuid.uuid4()),
            code=entity.code.upper(),
            discount_type=DiscountTypeEnum(entity.discount_type.value),
            discount_value=entity.discount_value,
            min_order_amount=entity.min_order_amount,
            max_discount_amount=entity.max_discount_amount,
            valid_from=entity.valid_from,
            valid_until=entity.valid_until,
            usage_limit=entity.usage_limit,
            used_count=entity.used_count,
            is_active=entity.is_active
        )