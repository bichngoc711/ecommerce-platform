from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import uuid

from infrastructure.models.refund_model import RefundModel, RefundStatusEnum, RefundReasonEnum
from infrastructure.repositories.base_repository import BaseRepository

class RefundRepository(BaseRepository[RefundModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, RefundModel)
    
    def find_by_payment_id(self, payment_id: str) -> List[RefundModel]:
        return self.db.query(RefundModel)\
            .filter(RefundModel.payment_id == payment_id)\
            .order_by(RefundModel.created_at.desc())\
            .all()
    
    def get_total_refunded(self, payment_id: str) -> float:
        result = self.db.query(func.sum(RefundModel.amount))\
            .filter(
                RefundModel.payment_id == payment_id,
                RefundModel.status == RefundStatusEnum.COMPLETED
            ).scalar()
        return result or 0.0
    
    def create_refund(self, payment_id: str, amount: float, reason: RefundReasonEnum,
                      reason_description: str = None, created_by: str = None) -> RefundModel:
        refund = RefundModel(
            id=str(uuid.uuid4()),
            payment_id=payment_id,
            amount=amount,
            reason=reason,
            reason_description=reason_description,
            created_by=created_by
        )
        self.save(refund)
        return refund
    
    def update_status(self, refund_id: str, status: RefundStatusEnum,
                      gateway_refund_id: str = None, gateway_response: dict = None) -> Optional[RefundModel]:
        refund = self.find_by_id(refund_id)
        if not refund:
            return None
        
        refund.status = status
        if gateway_refund_id:
            refund.gateway_refund_id = gateway_refund_id
        if gateway_response:
            refund.gateway_response = gateway_response
        
        if status == RefundStatusEnum.COMPLETED:
            refund.completed_at = datetime.now()
        
        self.db.flush()
        return refund