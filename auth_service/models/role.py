 
from dataclasses import dataclass
from typing import List

@dataclass
class Permission:
    name: str
    resource: str
    action: str  # create, read, update, delete

@dataclass
class Role:
    name: str
    permissions: List[Permission]
    description: str
    
    def has_permission(self, resource: str, action: str) -> bool:
        return any(p.resource == resource and p.action == action for p in self.permissions)

# Predefined permissions
PERMISSIONS = {
    'product_read': Permission('product_read', 'product', 'read'),
    'product_write': Permission('product_write', 'product', 'write'),
    'product_delete': Permission('product_delete', 'product', 'delete'),
    'order_read': Permission('order_read', 'order', 'read'),
    'order_write': Permission('order_write', 'order', 'write'),
    'user_read': Permission('user_read', 'user', 'read'),
    'user_write': Permission('user_write', 'user', 'write'),
    'admin_access': Permission('admin_access', 'admin', 'all'),
}

# Predefined roles
ROLES = {
    'customer': Role('customer', [PERMISSIONS['product_read'], PERMISSIONS['order_read'], PERMISSIONS['order_write']], 'Customer role'),
    'staff': Role('staff', [PERMISSIONS['product_read'], PERMISSIONS['product_write'], PERMISSIONS['order_read'], PERMISSIONS['user_read']], 'Staff role'),
    'admin': Role('admin', list(PERMISSIONS.values()), 'Administrator role'),
}