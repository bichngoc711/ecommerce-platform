 
from sqlalchemy import Column, String, Integer, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from infrastructure.database import Base

class OrderItemModel(Base):
    __tablename__ = 'order_items'
    
    id = Column(String(36), primary_key=True)
    order_id = Column(String(36), ForeignKey('orders.id', ondelete='CASCADE'), nullable=False)
    product_id = Column(String(36), nullable=False, index=True)
    variant_id = Column(String(36), nullable=True)
    name = Column(String(255), nullable=False)
    sku = Column(String(100), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    discount_amount = Column(Float, default=0.0)
    attributes = Column(JSON, default=dict)
    
    order = relationship("OrderModel", back_populates="items")
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'name': self.name,
            'sku': self.sku,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'discount_amount': self.discount_amount,
            'attributes': self.attributes
        }