from typing import TypeVar, Generic, Type, Optional, List
from sqlalchemy.orm import Session
from infrastructure.database import Base

T = TypeVar('T', bound=Base)

class BaseRepository(Generic[T]):
    
    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model
    
    def save(self, entity: T) -> T:
        self.db.add(entity)
        self.db.flush()
        return entity
    
    def find_by_id(self, id: str) -> Optional[T]:
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    def find_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    def update(self, entity: T) -> T:
        self.db.merge(entity)
        self.db.flush()
        return entity
    
    def delete(self, id: str) -> bool:
        entity = self.find_by_id(id)
        if entity:
            self.db.delete(entity)
            self.db.flush()
            return True
        return False
    
    def count(self) -> int:
        return self.db.query(self.model).count()