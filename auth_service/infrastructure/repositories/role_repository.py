from typing import Optional, List
from sqlalchemy.orm import Session
import uuid

from infrastructure.models.role_model import RoleModel, PermissionModel
from infrastructure.repositories.base_repository import BaseRepository
from domain.role import Role, Permission

class RoleRepository(BaseRepository[RoleModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, RoleModel)
    
    def find_by_name(self, name: str) -> Optional[RoleModel]:
        """Find role by name"""
        return self.db.query(RoleModel).filter(RoleModel.name == name).first()
    
    def find_with_permissions(self, role_id: str) -> Optional[RoleModel]:
        """Find role with permissions loaded"""
        return self.db.query(RoleModel).filter(RoleModel.id == role_id).first()
    
    def create_role(self, name: str, description: str = "") -> Optional[RoleModel]:
        """Create new role"""
        if self.find_by_name(name):
            return None
        
        role = RoleModel(
            id=str(uuid.uuid4()),
            name=name,
            description=description
        )
        
        self.save(role)
        return role
    
    def add_permission_to_role(self, role_id: str, permission_id: str) -> bool:
        """Add permission to role"""
        role = self.find_by_id(role_id)
        if not role:
            return False
        
        permission = self.db.query(PermissionModel).filter(PermissionModel.id == permission_id).first()
        if not permission:
            return False
        
        if permission not in role.permissions:
            role.permissions.append(permission)
            self.db.flush()
        
        return True
    
    def remove_permission_from_role(self, role_id: str, permission_id: str) -> bool:
        """Remove permission from role"""
        role = self.find_by_id(role_id)
        if not role:
            return False
        
        permission = self.db.query(PermissionModel).filter(PermissionModel.id == permission_id).first()
        if permission and permission in role.permissions:
            role.permissions.remove(permission)
            self.db.flush()
            return True
        
        return False
    
    def get_role_permissions(self, role_id: str) -> List[PermissionModel]:
        """Get all permissions for a role"""
        role = self.find_by_id(role_id)
        return role.permissions if role else []
    
    def to_domain(self, model: RoleModel) -> Role:
        """Convert model to domain entity"""
        permissions = [
            Permission(
                id=p.id,
                name=p.name,
                resource=p.resource,
                action=p.action
            )
            for p in model.permissions
        ]
        
        return Role(
            id=model.id,
            name=model.name,
            description=model.description or "",
            permissions=permissions
        )

class PermissionRepository(BaseRepository[PermissionModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, PermissionModel)
    
    def find_by_name(self, name: str) -> Optional[PermissionModel]:
        """Find permission by name"""
        return self.db.query(PermissionModel).filter(PermissionModel.name == name).first()
    
    def find_by_resource(self, resource: str) -> List[PermissionModel]:
        """Find permissions by resource"""
        return self.db.query(PermissionModel).filter(PermissionModel.resource == resource).all()
    
    def create_permission(self, name: str, resource: str, action: str) -> Optional[PermissionModel]:
        """Create new permission"""
        if self.find_by_name(name):
            return None
        
        permission = PermissionModel(
            id=str(uuid.uuid4()),
            name=name,
            resource=resource,
            action=action
        )
        
        self.save(permission)
        return permission
    
    def to_domain(self, model: PermissionModel) -> Permission:
        """Convert model to domain entity"""
        return Permission(
            id=model.id,
            name=model.name,
            resource=model.resource,
            action=model.action
        )