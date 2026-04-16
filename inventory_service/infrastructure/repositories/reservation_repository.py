from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_
from infrastructure.models.reservation_model import ReservationModel, ReservationStatusEnum
from infrastructure.repositories.base_repository import BaseRepository
from domain.reservation import Reservation, ReservationStatus
import uuid

class ReservationRepository(BaseRepository[ReservationModel]):
    
    def __init__(self, db: Session):
        super().__init__(db, ReservationModel)
    
    def find_by_order(self, order_id: str) -> List[ReservationModel]:
        """Find reservations by order ID"""
        return self.db.query(ReservationModel).filter(ReservationModel.order_id == order_id).all()
    
    def find_by_status(self, status: ReservationStatusEnum) -> List[ReservationModel]:
        """Find reservations by status"""
        return self.db.query(ReservationModel).filter(ReservationModel.status == status).all()
    
    def find_expired(self) -> List[ReservationModel]:
        """Find expired reservations"""
        return self.db.query(ReservationModel).filter(
            and_(
                ReservationModel.expires_at < datetime.now(),
                ReservationModel.status.in_([ReservationStatusEnum.PENDING, ReservationStatusEnum.CONFIRMED])
            )
        ).all()
    
    def find_pending_by_product(self, product_id: str, variant_id: Optional[str] = None) -> List[ReservationModel]:
        """Find pending reservations for a product"""
        query = self.db.query(ReservationModel).filter(
            and_(
                ReservationModel.product_id == product_id,
                ReservationModel.status == ReservationStatusEnum.PENDING
            )
        )
        if variant_id:
            query = query.filter(ReservationModel.variant_id == variant_id)
        return query.all()
    
    def confirm_reservation(self, reservation_id: str) -> bool:
        """Confirm reservation"""
        reservation = self.find_by_id(reservation_id)
        if not reservation or reservation.status != ReservationStatusEnum.PENDING:
            return False
        
        if reservation.expires_at < datetime.now():
            reservation.status = ReservationStatusEnum.EXPIRED
            return False
        
        reservation.status = ReservationStatusEnum.CONFIRMED
        reservation.confirmed_at = datetime.now()
        self.db.flush()
        return True
    
    def cancel_reservation(self, reservation_id: str) -> bool:
        """Cancel reservation"""
        reservation = self.find_by_id(reservation_id)
        if not reservation:
            return False
        
        if reservation.status in [ReservationStatusEnum.COMMITTED, ReservationStatusEnum.EXPIRED]:
            return False
        
        reservation.status = ReservationStatusEnum.CANCELLED
        reservation.cancelled_at = datetime.now()
        self.db.flush()
        return True
    
    def commit_reservation(self, reservation_id: str) -> bool:
        """Commit reservation (order completed)"""
        reservation = self.find_by_id(reservation_id)
        if not reservation or reservation.status != ReservationStatusEnum.CONFIRMED:
            return False
        
        reservation.status = ReservationStatusEnum.COMMITTED
        reservation.committed_at = datetime.now()
        self.db.flush()
        return True
    
    def delete_by_order(self, order_id: str) -> int:
        """Delete all reservations for an order"""
        result = self.db.query(ReservationModel).filter(
            ReservationModel.order_id == order_id
        ).delete()
        self.db.flush()
        return result
    
    def cleanup_expired(self) -> int:
        """Mark expired reservations and return count"""
        expired = self.find_expired()
        for res in expired:
            res.status = ReservationStatusEnum.EXPIRED
        self.db.flush()
        return len(expired)
    
    def get_reserved_quantity_by_product(self, product_id: str, variant_id: Optional[str] = None) -> int:
        """Get total reserved quantity for a product"""
        query = self.db.query(func.sum(ReservationModel.quantity)).filter(
            and_(
                ReservationModel.product_id == product_id,
                ReservationModel.status.in_([ReservationStatusEnum.PENDING, ReservationStatusEnum.CONFIRMED])
            )
        )
        if variant_id:
            query = query.filter(ReservationModel.variant_id == variant_id)
        
        result = query.scalar()
        return result if result else 0
    
    def to_domain(self, model: ReservationModel) -> Reservation:
        """Convert model to domain entity"""
        return Reservation(
            id=model.id,
            order_id=model.order_id,
            product_id=model.product_id,
            variant_id=model.variant_id,
            warehouse_id=model.warehouse_id,
            quantity=model.quantity,
            status=ReservationStatus(model.status.value) if model.status else ReservationStatus.PENDING,
            created_at=model.created_at,
            expires_at=model.expires_at,
            confirmed_at=model.confirmed_at,
            committed_at=model.committed_at
        )
    
    def to_model(self, entity: Reservation) -> ReservationModel:
        """Convert domain entity to model"""
        return ReservationModel(
            id=entity.id or str(uuid.uuid4()),
            order_id=entity.order_id,
            product_id=entity.product_id,
            variant_id=entity.variant_id,
            warehouse_id=entity.warehouse_id,
            quantity=entity.quantity,
            status=ReservationStatusEnum(entity.status.value) if entity.status else ReservationStatusEnum.PENDING,
            created_at=entity.created_at or datetime.now(),
            expires_at=entity.expires_at or (datetime.now() + timedelta(minutes=30)),
            confirmed_at=entity.confirmed_at,
            committed_at=entity.committed_at
        )