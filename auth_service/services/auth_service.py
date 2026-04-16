from typing import Optional
from infrastructure.database import get_db
from infrastructure.repositories.user_repository import UserRepository
from infrastructure.repositories.role_repository import RoleRepository, PermissionRepository
from infrastructure.models.user_model import UserRoleEnum
from domain.user import User, UserRole

class AuthService:
    
    @staticmethod
    def register(email: str, username: str, password: str) -> Optional[dict]:
        """Register new user"""
        with get_db() as db:
            repo = UserRepository(db)
            user = repo.create_user(email, username, password, UserRoleEnum.CUSTOMER)
            
            if user:
                return {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'role': user.role.value
                }
            return None
    
    @staticmethod
    def login(login: str, password: str) -> Optional[dict]:
        """Authenticate user"""
        with get_db() as db:
            repo = UserRepository(db)
            user = repo.authenticate(login, password)
            
            if user:
                return {
                    'id': user.id,
                    'email': user.email,
                    'username': user.username,
                    'role': user.role.value
                }
            return None
    
    @staticmethod
    def get_user_by_id(user_id: str) -> Optional[dict]:
        """Get user by ID"""
        with get_db() as db:
            repo = UserRepository(db)
            user = repo.find_by_id(user_id)
            
            if user:
                return user.to_dict()
            return None
    
    @staticmethod
    def change_password(user_id: str, old_password: str, new_password: str) -> bool:
        """Change user password"""
        with get_db() as db:
            repo = UserRepository(db)
            return repo.change_password(user_id, old_password, new_password)
    
    @staticmethod
    def init_default_roles_and_permissions():
        """Initialize default roles and permissions"""
        with get_db() as db:
            perm_repo = PermissionRepository(db)
            role_repo = RoleRepository(db)
            
            # Create default permissions
            permissions_data = [
                ('product_read', 'product', 'read'),
                ('product_write', 'product', 'write'),
                ('product_delete', 'product', 'delete'),
                ('order_read', 'order', 'read'),
                ('order_write', 'order', 'write'),
                ('user_read', 'user', 'read'),
                ('user_write', 'user', 'write'),
                ('admin_access', 'admin', 'all'),
            ]
            
            permissions = {}
            for name, resource, action in permissions_data:
                perm = perm_repo.find_by_name(name)
                if not perm:
                    perm = perm_repo.create_permission(name, resource, action)
                if perm:
                    permissions[name] = perm
            
            # Create default roles
            roles_config = [
                ('customer', 'Customer role', ['product_read', 'order_read', 'order_write']),
                ('staff', 'Staff role', ['product_read', 'product_write', 'order_read', 'user_read']),
                ('admin', 'Administrator role', list(permissions.keys())),
            ]
            
            for role_name, description, perm_names in roles_config:
                role = role_repo.find_by_name(role_name)
                if not role:
                    role = role_repo.create_role(role_name, description)
                
                if role:
                    for perm_name in perm_names:
                        if perm_name in permissions:
                            role_repo.add_permission_to_role(role.id, permissions[perm_name].id)