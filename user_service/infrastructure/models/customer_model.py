from sqlalchemy import Column, String, Integer, Float, Date, DateTime, Enum, JSON, Index
from sqlalchemy.sql import func
from infrastructure.database import Base
import enum

class CustomerStatusEnum(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLOCKED = "blocked"
    DELETED = "deleted"

class CustomerModel(Base):
    __tablename__ = 'customers'
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=True)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(10), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    status = Column(Enum(CustomerStatusEnum), default=CustomerStatusEnum.ACTIVE, nullable=False)
    loyalty_points = Column(Integer, default=0)
    total_orders = Column(Integer, default=0)
    total_spent = Column(Float, default=0.0)
    preferences = Column(JSON, default=dict)
    meta_data = Column(JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    last_order_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        Index('idx_customers_email', 'email'),
        Index('idx_customers_status', 'status'),
    )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'gender': self.gender,
            'avatar_url': self.avatar_url,
            'status': self.status.value if self.status else None,
            'loyalty_points': self.loyalty_points,
            'total_orders': self.total_orders,
            'total_spent': self.total_spent,
            'preferences': self.preferences,
            'meta_data': self.meta_data,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_order_at': self.last_order_at.isoformat() if self.last_order_at else None
        }