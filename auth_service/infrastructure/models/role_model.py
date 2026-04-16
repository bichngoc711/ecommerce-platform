from sqlalchemy import Column, String, Text, Table, ForeignKey
from sqlalchemy.orm import relationship
from infrastructure.database import Base

# Many-to-Many association table
role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', String(36), ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', String(36), ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True)
)

class PermissionModel(Base):
    __tablename__ = 'permissions'
    
    id = Column(String(36), primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    resource = Column(String(100), nullable=False)
    action = Column(String(50), nullable=False)
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'resource': self.resource,
            'action': self.action
        }

class RoleModel(Base):
    __tablename__ = 'roles'
    
    id = Column(String(36), primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    
    permissions = relationship('PermissionModel', secondary=role_permissions, lazy='joined')
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': [p.to_dict() for p in self.permissions]
        }