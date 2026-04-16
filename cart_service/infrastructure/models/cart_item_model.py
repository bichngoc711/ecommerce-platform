from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from infrastructure.database import Base

class CartItemModel(Base):
    __tablename__ = 'cart_items'
    
    id = Column(String(36), primary_key=True)
    cart_id = Column(String(36), ForeignKey('carts.id', ondelete='CASCADE'), nullable=False)
    product_id = Column(String(36), nullable=False, index=True)
    variant_id = Column(String(36), nullable=True)
    name = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Float, nullable=False)
    total_price = Column(Float, nullable=False)
    image_url = Column(String(500), nullable=True)
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    cart = relationship("CartModel", back_populates="items")
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'name': self.name,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'total_price': self.total_price,
            'image_url': self.image_url,
            'attributes': self.attributes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }