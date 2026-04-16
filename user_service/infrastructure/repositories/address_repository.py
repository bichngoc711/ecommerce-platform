from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import uuid

from infrastructure.models.address_model import AddressModel, AddressTypeEnum
from infrastructure.repositories.base_repository import BaseRepository

class AddressRepository(BaseRepository[AddressModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, AddressModel)
    
    def find_by_user_id(self, user_id: str) -> List[AddressModel]:
        return self.db.query(AddressModel)\
            .filter(AddressModel.user_id == user_id)\
            .order_by(AddressModel.is_default.desc(), AddressModel.created_at.desc())\
            .all()
    
    def find_default_address(self, user_id: str) -> Optional[AddressModel]:
        return self.db.query(AddressModel)\
            .filter(AddressModel.user_id == user_id, AddressModel.is_default == True)\
            .first()
    
    def create_address(self, user_id: str, address_data: dict) -> AddressModel:
        # If this is first address or set as default, update other addresses
        if address_data.get('is_default', False):
            self._unset_default_addresses(user_id)
        elif self.count_user_addresses(user_id) == 0:
            address_data['is_default'] = True
        
        address = AddressModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            address_type=AddressTypeEnum(address_data.get('address_type', 'home')),
            full_name=address_data['full_name'],
            phone=address_data['phone'],
            address_line1=address_data['address_line1'],
            address_line2=address_data.get('address_line2'),
            city=address_data['city'],
            state=address_data['state'],
            country=address_data['country'],
            postal_code=address_data['postal_code'],
            is_default=address_data.get('is_default', False)
        )
        self.save(address)
        return address
    
    def update_address(self, address_id: str, address_data: dict) -> Optional[AddressModel]:
        address = self.find_by_id(address_id)
        if not address:
            return None
        
        allowed_fields = ['address_type', 'full_name', 'phone', 'address_line1',
                         'address_line2', 'city', 'state', 'country', 'postal_code']
        
        for key, value in address_data.items():
            if key in allowed_fields and value is not None:
                if key == 'address_type':
                    setattr(address, key, AddressTypeEnum(value))
                else:
                    setattr(address, key, value)
        
        address.updated_at = datetime.now()
        self.db.flush()
        return address
    
    def set_default_address(self, address_id: str) -> Optional[AddressModel]:
        address = self.find_by_id(address_id)
        if not address:
            return None
        
        self._unset_default_addresses(address.user_id)
        address.is_default = True
        address.updated_at = datetime.now()
        self.db.flush()
        return address
    
    def _unset_default_addresses(self, user_id: str):
        self.db.query(AddressModel)\
            .filter(AddressModel.user_id == user_id, AddressModel.is_default == True)\
            .update({AddressModel.is_default: False, AddressModel.updated_at: datetime.now()})
    
    def count_user_addresses(self, user_id: str) -> int:
        return self.db.query(AddressModel)\
            .filter(AddressModel.user_id == user_id)\
            .count()