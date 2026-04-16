 
from sqlalchemy import Column, String, Integer, DateTime, Enum, Index, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from infrastructure.database import Base
import enum

class StockStatusEnum(str, enum.Enum):
    IN_STOCK = "in_stock"
    LOW_STOCK = "low_stock"
    OUT_OF_STOCK = "out_of_stock"
    PRE_ORDER = "pre_order"
    DISCONTINUED = "discontinued"

class StockModel(Base):
    __tablename__ = 'stocks'
    
    id = Column(String(36), primary_key=True)
    product_id = Column(String(36), nullable=False)
    variant_id = Column(String(36), nullable=True)
    warehouse_id = Column(String(36), nullable=False)
    sku = Column(String(100), unique=True, nullable=False)
    quantity = Column(Integer, default=0, nullable=False)
    reserved_quantity = Column(Integer, default=0, nullable=False)
    reorder_point = Column(Integer, default=10, nullable=False)
    reorder_quantity = Column(Integer, default=50, nullable=False)
    status = Column(Enum(StockStatusEnum), default=StockStatusEnum.IN_STOCK, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Indexes
    __table_args__ = (
        Index('idx_stock_product_id', 'product_id'),
        Index('idx_stock_variant_id', 'variant_id'),
        Index('idx_stock_warehouse_id', 'warehouse_id'),
        Index('idx_stock_sku', 'sku'),
        Index('idx_stock_status', 'status'),
    )
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'product_id': self.product_id,
            'variant_id': self.variant_id,
            'warehouse_id': self.warehouse_id,
            'sku': self.sku,
            'quantity': self.quantity,
            'reserved_quantity': self.reserved_quantity,
            'reorder_point': self.reorder_point,
            'reorder_quantity': self.reorder_quantity,
            'status': self.status.value if self.status else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }