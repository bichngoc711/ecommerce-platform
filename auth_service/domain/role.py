from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Permission:
    id: Optional[str] = None
    name: str = ""
    resource: str = ""
    action: str = ""  # create, read, update, delete
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'resource': self.resource,
            'action': self.action
        }

@dataclass
class Role:
    id: Optional[str] = None
    name: str = ""
    description: str = ""
    permissions: List[Permission] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': [p.to_dict() for p in self.permissions]
        }
    
    def has_permission(self, resource: str, action: str) -> bool:
        return any(p.resource == resource and p.action == action for p in self.permissions)