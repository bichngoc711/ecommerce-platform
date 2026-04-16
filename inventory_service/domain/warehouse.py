from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class WarehouseAddress:
    street: str = ""
    city: str = ""
    state: str = ""
    country: str = ""
    postal_code: str = ""
    phone: Optional[str] = None

@dataclass
class Warehouse:
    id: Optional[str] = None
    name: str = ""
    code: str = ""
    address: WarehouseAddress = field(default_factory=WarehouseAddress)
    is_active: bool = True
    is_primary: bool = False
    capacity: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'address': {
                'street': self.address.street,
                'city': self.address.city,
                'state': self.address.state,
                'country': self.address.country,
                'postal_code': self.address.postal_code,
                'phone': self.address.phone
            },
            'is_active': self.is_active,
            'is_primary': self.is_primary,
            'capacity': self.capacity,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Warehouse':
        address = WarehouseAddress(
            street=data['address']['street'],
            city=data['address']['city'],
            state=data['address']['state'],
            country=data['address']['country'],
            postal_code=data['address']['postal_code'],
            phone=data['address'].get('phone')
        )
        return cls(
            id=data['id'],
            name=data['name'],
            code=data['code'],
            address=address,
            is_active=data.get('is_active', True),
            is_primary=data.get('is_primary', False),
            capacity=data.get('capacity', 0)
        )