 
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

@dataclass
class ProductType:
    id: Optional[str] = None
    name: str = ""
    slug: str = ""
    description: str = ""
    attributes_schema: List[Dict[str, Any]] = field(default_factory=list)
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.slug and self.name:
            import re
            self.slug = re.sub(r'[^a-z0-9]+', '-', self.name.lower()).strip('-')
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'attributes_schema': self.attributes_schema,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }