from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import uuid

from infrastructure.models.payment_model import PaymentModel, PaymentStatusEnum, PaymentMethodEnum
from infrastructure.repositories.base_repository import BaseRepository

class PaymentRepository(BaseRepository[PaymentModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, PaymentModel)
    
    def find_by_user_id(self, user_id: str, skip: int = 0, limit: int = 20) -> List[PaymentModel]:
        return self.db.query(PaymentModel)\
            .filter(PaymentModel.user_id == user_id)\
            .order_by(PaymentModel.created_at.desc())\
            .offset(skip).limit(limit).all()
    
    def find_by_order_id(self, order_id: str) -> Optional[PaymentModel]:
        return self.db.query(PaymentModel)\
            .filter(PaymentModel.order_id == order_id)\
            .first()
    
    def find_by_gateway_payment_id(self, gateway_payment_id: str) -> Optional[PaymentModel]:
        return self.db.query(PaymentModel)\
            .filter(PaymentModel.gateway_payment_id == gateway_payment_id)\
            .first()
    
    def create_payment(self, user_id: str, amount: float, payment_method: PaymentMethodEnum,
                       order_id: str = None, currency: str = "USD", description: str = None) -> PaymentModel:
        payment = PaymentModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            order_id=order_id,
            amount=amount,
            currency=currency,
            payment_method=payment_method,
            description=description
        )
        self.save(payment)
        return payment
    
    def update_status(self, payment_id: str, status: PaymentStatusEnum,
                      gateway_payment_id: str = None, gateway_response: dict = None) -> Optional[PaymentModel]:
        payment = self.find_by_id(payment_id)
        if not payment:
            return None
        
        payment.status = status
        if gateway_payment_id:
            payment.gateway_payment_id = gateway_payment_id
        if gateway_response:
            payment.gateway_response = gateway_response
        
        if status == PaymentStatusEnum.COMPLETED:
            payment.completed_at = datetime.now()
        
        payment.updated_at = datetime.now()
        self.db.flush()
        return payment
    
    def get_total_spent(self, user_id: str) -> float:
        result = self.db.query(func.sum(PaymentModel.amount))\
            .filter(
                PaymentModel.user_id == user_id,
                PaymentModel.status == PaymentStatusEnum.COMPLETED
            ).scalar()
        return result or 0.0