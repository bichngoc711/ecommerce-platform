from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from infrastructure.models.stock_model import StockModel, StockStatusEnum
from infrastructure.repositories.base_repository import BaseRepository
from domain.stock import Stock, StockStatus
import uuid

class StockRepository(BaseRepository[StockModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, StockModel)
    
    def find_by_product(self, product_id: str, variant_id: Optional[str] = None) -> List[StockModel]:
        """Find stocks by product ID and optionally variant ID"""
        query = self.db.query(StockModel).filter(StockModel.product_id == product_id)
        if variant_id:
            query = query.filter(StockModel.variant_id == variant_id)
        return query.all()
    
    def find_by_warehouse(self, warehouse_id: str) -> List[StockModel]:
        """Find stocks by warehouse ID"""
        return self.db.query(StockModel).filter(StockModel.warehouse_id == warehouse_id).all()
    
    def find_by_sku(self, sku: str) -> Optional[StockModel]:
        """Find stock by SKU"""
        return self.db.query(StockModel).filter(StockModel.sku == sku).first()
    
    def find_low_stock(self) -> List[StockModel]:
        """Find stocks that need reordering"""
        return self.db.query(StockModel).filter(
            and_(
                StockModel.quantity - StockModel.reserved_quantity <= StockModel.reorder_point,
                StockModel.status != StockStatusEnum.DISCONTINUED
            )
        ).all()
    
    def find_out_of_stock(self) -> List[StockModel]:
        """Find out of stock items"""
        return self.db.query(StockModel).filter(
            StockModel.status == StockStatusEnum.OUT_OF_STOCK
        ).all()
    
    def find_available_for_fulfillment(self, product_id: str, variant_id: Optional[str], quantity: int) -> Optional[StockModel]:
        """Find stock with enough available quantity"""
        query = self.db.query(StockModel).filter(
            and_(
                StockModel.product_id == product_id,
                StockModel.quantity - StockModel.reserved_quantity >= quantity,
                StockModel.status.in_([StockStatusEnum.IN_STOCK, StockStatusEnum.LOW_STOCK])
            )
        )
        if variant_id:
            query = query.filter(StockModel.variant_id == variant_id)
        return query.first()
    
    def get_total_available(self, product_id: str, variant_id: Optional[str] = None) -> int:
        """Get total available quantity across warehouses"""
        query = self.db.query(func.sum(StockModel.quantity - StockModel.reserved_quantity)).filter(
            StockModel.product_id == product_id
        )
        if variant_id:
            query = query.filter(StockModel.variant_id == variant_id)
        
        result = query.scalar()
        return result if result else 0
    
    def get_total_reserved(self, product_id: str, variant_id: Optional[str] = None) -> int:
        """Get total reserved quantity across warehouses"""
        query = self.db.query(func.sum(StockModel.reserved_quantity)).filter(
            StockModel.product_id == product_id
        )
        if variant_id:
            query = query.filter(StockModel.variant_id == variant_id)
        
        result = query.scalar()
        return result if result else 0
    
    def reserve_stock(self, stock_id: str, quantity: int) -> bool:
        """Reserve stock quantity"""
        stock = self.find_by_id(stock_id)
        if not stock:
            return False
        
        available = stock.quantity - stock.reserved_quantity
        if available < quantity:
            return False
        
        stock.reserved_quantity += quantity
        
        # Update status
        new_available = stock.quantity - stock.reserved_quantity
        if new_available <= 0:
            stock.status = StockStatusEnum.OUT_OF_STOCK
        elif new_available <= stock.reorder_point:
            stock.status = StockStatusEnum.LOW_STOCK
        
        self.db.flush()
        return True
    
    def release_stock(self, stock_id: str, quantity: int) -> bool:
        """Release reserved stock"""
        stock = self.find_by_id(stock_id)
        if not stock or stock.reserved_quantity < quantity:
            return False
        
        stock.reserved_quantity -= quantity
        
        # Update status
        new_available = stock.quantity - stock.reserved_quantity
        if new_available > stock.reorder_point:
            stock.status = StockStatusEnum.IN_STOCK
        elif new_available > 0:
            stock.status = StockStatusEnum.LOW_STOCK
        
        self.db.flush()
        return True
    
    def commit_stock(self, stock_id: str, quantity: int) -> bool:
        """Commit reserved stock (actual sale)"""
        stock = self.find_by_id(stock_id)
        if not stock or stock.reserved_quantity < quantity:
            return False
        
        stock.quantity -= quantity
        stock.reserved_quantity -= quantity
        
        # Update status
        new_available = stock.quantity - stock.reserved_quantity
        if new_available <= 0:
            stock.status = StockStatusEnum.OUT_OF_STOCK
        elif new_available <= stock.reorder_point:
            stock.status = StockStatusEnum.LOW_STOCK
        else:
            stock.status = StockStatusEnum.IN_STOCK
        
        self.db.flush()
        return True
    
    def add_stock(self, stock_id: str, quantity: int) -> bool:
        """Add stock quantity"""
        if quantity <= 0:
            return False
        
        stock = self.find_by_id(stock_id)
        if not stock:
            return False
        
        stock.quantity += quantity
        
        # Update status
        new_available = stock.quantity - stock.reserved_quantity
        if new_available > stock.reorder_point:
            stock.status = StockStatusEnum.IN_STOCK
        elif new_available > 0:
            stock.status = StockStatusEnum.LOW_STOCK
        
        self.db.flush()
        return True
    
    def remove_stock(self, stock_id: str, quantity: int) -> bool:
        """Remove stock quantity (damaged/lost)"""
        if quantity <= 0:
            return False
        
        stock = self.find_by_id(stock_id)
        if not stock:
            return False
        
        available = stock.quantity - stock.reserved_quantity
        if available < quantity:
            return False
        
        stock.quantity -= quantity
        
        # Update status
        new_available = stock.quantity - stock.reserved_quantity
        if new_available <= 0:
            stock.status = StockStatusEnum.OUT_OF_STOCK
        elif new_available <= stock.reorder_point:
            stock.status = StockStatusEnum.LOW_STOCK
        
        self.db.flush()
        return True
    
    def to_domain(self, model: StockModel) -> Stock:
        """Convert model to domain entity"""
        return Stock(
            id=model.id,
            product_id=model.product_id,
            variant_id=model.variant_id,
            warehouse_id=model.warehouse_id,
            sku=model.sku,
            quantity=model.quantity,
            reserved_quantity=model.reserved_quantity,
            reorder_point=model.reorder_point,
            reorder_quantity=model.reorder_quantity,
            status=StockStatus(model.status.value) if model.status else StockStatus.IN_STOCK
        )
    
    def to_model(self, entity: Stock) -> StockModel:
        """Convert domain entity to model"""
        return StockModel(
            id=entity.id or str(uuid.uuid4()),
            product_id=entity.product_id,
            variant_id=entity.variant_id,
            warehouse_id=entity.warehouse_id,
            sku=entity.sku,
            quantity=entity.quantity,
            reserved_quantity=entity.reserved_quantity,
            reorder_point=entity.reorder_point,
            reorder_quantity=entity.reorder_quantity,
            status=StockStatusEnum(entity.status.value) if entity.status else StockStatusEnum.IN_STOCK
        )