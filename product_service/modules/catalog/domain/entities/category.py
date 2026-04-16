 
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
import uuid

@dataclass
class Category:
    id: Optional[str] = None
    name: str = ""
    slug: str = ""
    description: str = ""
    parent_id: Optional[str] = None
    level: int = 0
    path: str = ""
    image_url: Optional[str] = None
    is_active: bool = True
    display_order: int = 0
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
    children: List['Category'] = field(default_factory=list)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())
        if not self.slug and self.name:
            import re
            self.slug = re.sub(r'[^a-z0-9]+', '-', self.name.lower()).strip('-')
    
    def to_dict(self, include_children: bool = False) -> dict:
        result = {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'parent_id': self.parent_id,
            'level': self.level,
            'path': self.path,
            'image_url': self.image_url,
            'is_active': self.is_active,
            'display_order': self.display_order,
            'seo_title': self.seo_title,
            'seo_description': self.seo_description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        if include_children:
            result['children'] = [c.to_dict(include_children) for c in self.children]
        return result
    
    def get_full_path(self) -> str:
        if self.path:
            return self.path
        return self.slug
    
    def get_ancestor_ids(self) -> List[str]:
        if self.path:
            return self.path.split('/')
        return []