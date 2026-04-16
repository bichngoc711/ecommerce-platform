from typing import TypeVar, Generic, Type, Optional, List
from sqlalchemy.orm import Session
from infrastructure.database import Base

T = TypeVar('T', bound=Base)

class BaseRepository(Generic[T]):
    """Base repository with CRUD operations"""
    
    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model
    
    def save(self, entity: T) -> T:
        """Save entity to database"""
        self.db.add(entity)
        self.db.flush()
        return entity
    
    def save_all(self, entities: List[T]) -> List[T]:
        """Save multiple entities"""
        self.db.add_all(entities)
        self.db.flush()
        return entities
    
    def find_by_id(self, id: str) -> Optional[T]:
        """Find entity by ID"""
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    def find_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Find all entities with pagination"""
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    def update(self, entity: T) -> T:
        """Update entity"""
        self.db.merge(entity)
        self.db.flush()
        return entity
    
    def delete(self, id: str) -> bool:
        """Delete entity by ID"""
        entity = self.find_by_id(id)
        if entity:
            self.db.delete(entity)
            self.db.flush()
            return True
        return False
    
    def delete_all(self, entities: List[T]) -> bool:
        """Delete multiple entities"""
        for entity in entities:
            self.db.delete(entity)
        self.db.flush()
        return True
    
    def count(self) -> int:
        """Count total entities"""
        return self.db.query(self.model).count()
    
    def exists(self, id: str) -> bool:
        """Check if entity exists"""
        return self.db.query(self.model).filter(self.model.id == id).first() is not None