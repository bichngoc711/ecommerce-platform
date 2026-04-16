from typing import Optional, List
from sqlalchemy.orm import Session
from infrastructure.models.warehouse_model import WarehouseModel
from infrastructure.repositories.base_repository import BaseRepository
from domain.warehouse import Warehouse, WarehouseAddress
import uuid

class WarehouseRepository(BaseRepository[WarehouseModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, WarehouseModel)
    
    def find_by_code(self, code: str) -> Optional[WarehouseModel]:
        """Find warehouse by code"""
        return self.db.query(WarehouseModel).filter(WarehouseModel.code == code).first()
    
    def find_active(self) -> List[WarehouseModel]:
        """Find all active warehouses"""
        return self.db.query(WarehouseModel).filter(WarehouseModel.is_active == True).all()
    
    def find_primary(self) -> Optional[WarehouseModel]:
        """Find primary warehouse"""
        return self.db.query(WarehouseModel).filter(
            WarehouseModel.is_active == True,
            WarehouseModel.is_primary == True
        ).first()
    
    def set_primary(self, warehouse_id: str) -> bool:
        """Set warehouse as primary"""
        # Remove primary flag from all warehouses
        self.db.query(WarehouseModel).update({WarehouseModel.is_primary: False})
        
        # Set new primary
        warehouse = self.find_by_id(warehouse_id)
        if warehouse:
            warehouse.is_primary = True
            self.db.flush()
            return True
        return False
    
    def to_domain(self, model: WarehouseModel) -> Warehouse:
        """Convert model to domain entity"""
        address = WarehouseAddress(
            street=model.street,
            city=model.city,
            state=model.state,
            country=model.country,
            postal_code=model.postal_code,
            phone=model.phone
        )
        
        return Warehouse(
            id=model.id,
            name=model.name,
            code=model.code,
            address=address,
            is_active=model.is_active,
            is_primary=model.is_primary,
            capacity=model.capacity
        )
    
    def to_model(self, entity: Warehouse) -> WarehouseModel:
        """Convert domain entity to model"""
        return WarehouseModel(
            id=entity.id or str(uuid.uuid4()),
            name=entity.name,
            code=entity.code,
            street=entity.address.street,
            city=entity.address.city,
            state=entity.address.state,
            country=entity.address.country,
            postal_code=entity.address.postal_code,
            phone=entity.address.phone,
            is_active=entity.is_active,
            is_primary=entity.is_primary,
            capacity=entity.capacity
        )