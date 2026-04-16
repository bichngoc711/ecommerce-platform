 
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from infrastructure.database import Base

class WarehouseModel(Base):
    __tablename__ = 'warehouses'
    
    id = Column(String(36), primary_key=True)
    name = Column(String(200), nullable=False)
    code = Column(String(50), unique=True, nullable=False)
    
    # Address fields
    street = Column(String(200), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    country = Column(String(100), nullable=False)
    postal_code = Column(String(20), nullable=False)
    phone = Column(String(20), nullable=True)
    
    is_active = Column(Boolean, default=True, nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)
    capacity = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Indexes
    __table_args__ = (
        Index('idx_warehouse_code', 'code'),
        Index('idx_warehouse_is_active', 'is_active'),
        Index('idx_warehouse_is_primary', 'is_primary'),
    )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'address': {
                'street': self.street,
                'city': self.city,
                'state': self.state,
                'country': self.country,
                'postal_code': self.postal_code,
                'phone': self.phone
            },
            'is_active': self.is_active,
            'is_primary': self.is_primary,
            'capacity': self.capacity,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }