from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

from infrastructure.models.shipping_model import ShippingModel, ShippingStatusEnum
from infrastructure.repositories.base_repository import BaseRepository
import uuid

class ShippingRepository(BaseRepository[ShippingModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, ShippingModel)
    
    def find_by_order_id(self, order_id: str) -> Optional[ShippingModel]:
        return self.db.query(ShippingModel)\
            .filter(ShippingModel.order_id == order_id)\
            .first()
    
    def find_by_tracking_number(self, tracking_number: str) -> Optional[ShippingModel]:
        return self.db.query(ShippingModel)\
            .filter(ShippingModel.tracking_number == tracking_number)\
            .first()
    
    def find_pending_shipments(self) -> List[ShippingModel]:
        return self.db.query(ShippingModel)\
            .filter(ShippingModel.status.in_([
                ShippingStatusEnum.PENDING,
                ShippingStatusEnum.PROCESSING
            ]))\
            .all()
    
    def find_in_transit(self) -> List[ShippingModel]:
        return self.db.query(ShippingModel)\
            .filter(ShippingModel.status.in_([
                ShippingStatusEnum.SHIPPED,
                ShippingStatusEnum.IN_TRANSIT,
                ShippingStatusEnum.OUT_FOR_DELIVERY
            ]))\
            .all()
    
    def create_shipping(self, order_id: str, shipping_data: dict) -> ShippingModel:
        shipping = ShippingModel(
            id=str(uuid.uuid4()),
            order_id=order_id,
            recipient_name=shipping_data['recipient_name'],
            phone=shipping_data['phone'],
            email=shipping_data.get('email'),
            address_line1=shipping_data['address_line1'],
            address_line2=shipping_data.get('address_line2'),
            city=shipping_data['city'],
            state=shipping_data['state'],
            country=shipping_data['country'],
            postal_code=shipping_data['postal_code'],
            shipping_method=shipping_data.get('shipping_method', 'standard')
        )
        self.save(shipping)
        return shipping
    
    def update_status(self, shipping_id: str, status: ShippingStatusEnum,
                      tracking_number: Optional[str] = None,
                      carrier: Optional[str] = None) -> Optional[ShippingModel]:
        shipping = self.find_by_id(shipping_id)
        if not shipping:
            return None
        
        shipping.status = status
        now = datetime.now()
        
        if tracking_number:
            shipping.tracking_number = tracking_number
        if carrier:
            shipping.carrier = carrier
        
        if status == ShippingStatusEnum.SHIPPED:
            shipping.shipped_at = now
        elif status == ShippingStatusEnum.DELIVERED:
            shipping.delivered_at = now
        
        shipping.updated_at = now
        self.db.flush()
        return shipping
    
    def update_tracking(self, shipping_id: str, tracking_number: str,
                        carrier: str) -> Optional[ShippingModel]:
        shipping = self.find_by_id(shipping_id)
        if not shipping:
            return None
        
        shipping.tracking_number = tracking_number
        shipping.carrier = carrier
        shipping.status = ShippingStatusEnum.SHIPPED
        shipping.shipped_at = datetime.now()
        shipping.updated_at = datetime.now()
        
        self.db.flush()
        return shipping