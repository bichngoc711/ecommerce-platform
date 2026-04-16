from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import uuid

from infrastructure.models.customer_model import CustomerModel, CustomerStatusEnum
from infrastructure.repositories.base_repository import BaseRepository

class CustomerRepository(BaseRepository[CustomerModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, CustomerModel)
    
    def find_by_user_id(self, user_id: str) -> Optional[CustomerModel]:
        return self.db.query(CustomerModel)\
            .filter(CustomerModel.user_id == user_id)\
            .first()
    
    def find_by_email(self, email: str) -> Optional[CustomerModel]:
        return self.db.query(CustomerModel)\
            .filter(CustomerModel.email == email)\
            .first()
    
    def find_active_customers(self, skip: int = 0, limit: int = 100) -> List[CustomerModel]:
        return self.db.query(CustomerModel)\
            .filter(CustomerModel.status == CustomerStatusEnum.ACTIVE)\
            .offset(skip).limit(limit)\
            .all()
    
    def create_customer(self, user_id: str, email: str, first_name: str, 
                        last_name: str, phone: str = None) -> CustomerModel:
        customer = CustomerModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone
        )
        self.save(customer)
        return customer
    
    def update_profile(self, customer_id: str, **kwargs) -> Optional[CustomerModel]:
        customer = self.find_by_id(customer_id)
        if not customer:
          return None
    
        allowed_fields = ['first_name', 'last_name', 'phone', 'date_of_birth', 
                     'gender', 'avatar_url', 'preferences', 'meta_data']  
        for key, value in kwargs.items():
           if key in allowed_fields and value is not None:
            setattr(customer, key, value)
    
        customer.updated_at = datetime.now()
        self.db.flush()
        return customer
    
    def update_status(self, customer_id: str, status: CustomerStatusEnum) -> Optional[CustomerModel]:
        customer = self.find_by_id(customer_id)
        if customer:
            customer.status = status
            customer.updated_at = datetime.now()
            self.db.flush()
        return customer
    
    def add_loyalty_points(self, customer_id: str, points: int) -> Optional[CustomerModel]:
        customer = self.find_by_id(customer_id)
        if customer:
            customer.loyalty_points += points
            customer.updated_at = datetime.now()
            self.db.flush()
        return customer
    
    def increment_order_stats(self, customer_id: str, amount: float) -> Optional[CustomerModel]:
        customer = self.find_by_id(customer_id)
        if customer:
            customer.total_orders += 1
            customer.total_spent += amount
            customer.last_order_at = datetime.now()
            customer.updated_at = datetime.now()
            self.db.flush()
        return customer