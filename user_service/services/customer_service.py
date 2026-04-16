from typing import Optional, List, Dict
from infrastructure.database import get_db
from infrastructure.repositories.customer_repository import CustomerRepository
from infrastructure.repositories.address_repository import AddressRepository
from infrastructure.models.customer_model import CustomerStatusEnum
from domain.customer import Customer, CustomerStatus
from domain.address import Address, AddressType
import uuid

class CustomerService:
    
    @staticmethod
    def create_customer(user_id: str, email: str, first_name: str, 
                        last_name: str, phone: str = None) -> Optional[Dict]:
        """Create new customer profile"""
        with get_db() as db:
            repo = CustomerRepository(db)
            
            existing = repo.find_by_email(email)
            if existing:
                return None
            
            customer = repo.create_customer(user_id, email, first_name, last_name, phone)
            return customer.to_dict()
    
    @staticmethod
    def get_customer_by_user_id(user_id: str) -> Optional[Dict]:
        """Get customer by user_id"""
        with get_db() as db:
            repo = CustomerRepository(db)
            customer = repo.find_by_user_id(user_id)
            return customer.to_dict() if customer else None
    
    @staticmethod
    def get_customer_with_addresses(user_id: str) -> Optional[Dict]:
        """Get customer with addresses"""
        with get_db() as db:
            customer_repo = CustomerRepository(db)
            address_repo = AddressRepository(db)
            
            customer = customer_repo.find_by_user_id(user_id)
            if not customer:
                return None
            
            addresses = address_repo.find_by_user_id(user_id)
            
            result = customer.to_dict()
            result['addresses'] = [addr.to_dict() for addr in addresses]
            return result
    
    @staticmethod
    def update_customer(user_id: str, data: Dict) -> Optional[Dict]:
        """Update customer profile"""
        with get_db() as db:
            repo = CustomerRepository(db)
            customer = repo.find_by_user_id(user_id)
            
            if not customer:
                return None
            
            updated = repo.update_profile(customer.id, **data)
            return updated.to_dict() if updated else None
    
    @staticmethod
    def update_customer_status(user_id: str, status: str) -> Optional[Dict]:
        """Update customer status"""
        with get_db() as db:
            repo = CustomerRepository(db)
            customer = repo.find_by_user_id(user_id)
            
            if not customer:
                return None
            
            try:
                status_enum = CustomerStatusEnum(status)
            except ValueError:
                return None
            
            updated = repo.update_status(customer.id, status_enum)
            return updated.to_dict() if updated else None
    
    @staticmethod
    def add_loyalty_points(user_id: str, points: int) -> Optional[Dict]:
        """Add loyalty points to customer"""
        with get_db() as db:
            repo = CustomerRepository(db)
            customer = repo.find_by_user_id(user_id)
            
            if not customer:
                return None
            
            updated = repo.add_loyalty_points(customer.id, points)
            return updated.to_dict() if updated else None
    
    @staticmethod
    def increment_order_stats(user_id: str, amount: float) -> Optional[Dict]:
        """Update order statistics"""
        with get_db() as db:
            repo = CustomerRepository(db)
            customer = repo.find_by_user_id(user_id)
            
            if not customer:
                return None
            
            updated = repo.increment_order_stats(customer.id, amount)
            return updated.to_dict() if updated else None
    
    @staticmethod
    def search_customers(query: str, skip: int = 0, limit: int = 20) -> List[Dict]:
        """Search customers"""
        with get_db() as db:
            repo = CustomerRepository(db)
            # This would need a search method in repository
            customers = repo.find_all(skip, limit)
            return [c.to_dict() for c in customers]
    
    @staticmethod
    def get_customer_statistics(user_id: str) -> Dict:
        """Get customer statistics"""
        with get_db() as db:
            repo = CustomerRepository(db)
            customer = repo.find_by_user_id(user_id)
            
            if not customer:
                return {}
            
            return {
                'total_orders': customer.total_orders,
                'total_spent': customer.total_spent,
                'loyalty_points': customer.loyalty_points,
                'member_since': customer.created_at.isoformat() if customer.created_at else None,
                'last_order': customer.last_order_at.isoformat() if customer.last_order_at else None
            }