from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BasePaymentGateway(ABC):
    
    @abstractmethod
    def process_payment(self, amount: float, currency: str, payment_method: str,
                        metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a payment"""
        pass
    
    @abstractmethod
    def refund_payment(self, gateway_payment_id: str, amount: Optional[float] = None,
                       reason: str = None) -> Dict[str, Any]:
        """Refund a payment"""
        pass
    
    @abstractmethod
    def verify_webhook(self, payload: Dict[str, Any], signature: str) -> bool:
        """Verify webhook signature"""
        pass
    
    @abstractmethod
    def get_payment_status(self, gateway_payment_id: str) -> Dict[str, Any]:
        """Get payment status from gateway"""
        pass