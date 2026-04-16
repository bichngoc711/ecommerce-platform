 
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
import uuid

@dataclass
class Brand:
    id: Optional[str] = None
    name: str = ""
    slug: str = ""
    description: str = ""
    logo_url: Optional[str] = None
    website: Optional[str] = None
    is_active: bool = True
    display_order: int = 0
    seo_title: Optional[str] = None
    seo_description: Optional[str] = None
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
            'logo_url': self.logo_url,
            'website': self.website,
            'is_active': self.is_active,
            'display_order': self.display_order,
            'seo_title': self.seo_title,
            'seo_description': self.seo_description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }