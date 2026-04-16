from typing import Optional, Dict, Any
from infrastructure.database import get_db
from infrastructure.repositories.payment_repository import PaymentRepository
from infrastructure.repositories.refund_repository import RefundRepository
from infrastructure.models.payment_model import PaymentStatusEnum, PaymentMethodEnum
from infrastructure.models.refund_model import RefundStatusEnum, RefundReasonEnum
from infrastructure.gateways.stripe_gateway import StripeGateway
from infrastructure.gateways.paypal_gateway import PayPalGateway
from infrastructure.gateways.momo_gateway import MoMoGateway

class PaymentService:
    
    def __init__(self):
        self.gateways = {
            'credit_card': StripeGateway(),
            'debit_card': StripeGateway(),
            'paypal': PayPalGateway(),
            'momo': MoMoGateway()
        }
    
    def get_gateway(self, payment_method: str):
        """Get appropriate payment gateway"""
        gateway = self.gateways.get(payment_method)
        if not gateway:
            gateway = StripeGateway()
        return gateway
    
    def process_payment(self, user_id: str, amount: float, payment_method: str,
                        order_id: str = None, currency: str = "USD",
                        description: str = None, metadata: dict = None) -> Dict[str, Any]:
        """Process a payment"""
        with get_db() as db:
            payment_repo = PaymentRepository(db)
            
            # Map payment method to enum
            method_map = {
                'card': PaymentMethodEnum.CREDIT_CARD,
                'credit_card': PaymentMethodEnum.CREDIT_CARD,
                'debit_card': PaymentMethodEnum.DEBIT_CARD,
                'paypal': PaymentMethodEnum.PAYPAL,
                'momo': PaymentMethodEnum.MOMO,
                'bank_transfer': PaymentMethodEnum.BANK_TRANSFER,
                'cod': PaymentMethodEnum.COD
            }
            payment_method_enum = method_map.get(payment_method, PaymentMethodEnum.CREDIT_CARD)
            
            # Create payment record
            payment = payment_repo.create_payment(
                user_id=user_id,
                order_id=order_id,
                amount=amount,
                payment_method=payment_method_enum,
                currency=currency,
                description=description
            )
            
            # Process with gateway
            gateway = self.get_gateway(payment_method)
            gateway_result = gateway.process_payment(
                amount=amount,
                currency=currency,
                payment_method=payment_method,
                metadata={
                    'payment_id': payment.id,
                    'order_id': order_id,
                    'user_id': user_id,
                    'description': description,
                    **(metadata or {})
                }
            )
            
            if gateway_result.get('success'):
                if gateway_result.get('status') == 'completed':
                    payment_repo.update_status(
                        payment.id,
                        PaymentStatusEnum.COMPLETED,
                        gateway_payment_id=gateway_result.get('gateway_payment_id'),
                        gateway_response=gateway_result.get('response')
                    )
                else:
                    payment_repo.update_status(
                        payment.id,
                        PaymentStatusEnum.PROCESSING,
                        gateway_payment_id=gateway_result.get('gateway_payment_id'),
                        gateway_response=gateway_result.get('response')
                    )
                
                return {
                    'success': True,
                    'payment_id': payment.id,
                    'status': payment.status.value,
                    'gateway_payment_id': gateway_result.get('gateway_payment_id'),
                    'pay_url': gateway_result.get('pay_url'),
                    'approve_link': gateway_result.get('approve_link'),
                    'client_secret': gateway_result.get('client_secret')
                }
            else:
                payment_repo.update_status(
                    payment.id,
                    PaymentStatusEnum.FAILED,
                    gateway_response={'error': gateway_result.get('error')}
                )
                
                return {
                    'success': False,
                    'payment_id': payment.id,
                    'error': gateway_result.get('error')
                }
    
    def process_refund(self, payment_id: str, amount: Optional[float] = None,
                       reason: str = None, created_by: str = None) -> Dict[str, Any]:
        """Process a refund"""
        with get_db() as db:
            payment_repo = PaymentRepository(db)
            refund_repo = RefundRepository(db)
            
            payment = payment_repo.find_by_id(payment_id)
            if not payment:
                return {'success': False, 'error': 'Payment not found'}
            
            if payment.status not in [PaymentStatusEnum.COMPLETED, PaymentStatusEnum.PARTIALLY_REFUNDED]:
                return {'success': False, 'error': 'Payment cannot be refunded'}
            
            # Calculate refundable amount
            total_refunded = refund_repo.get_total_refunded(payment_id)
            refundable = payment.amount - total_refunded
            
            refund_amount = amount if amount else refundable
            if refund_amount > refundable:
                return {'success': False, 'error': f'Maximum refundable amount is {refundable}'}
            
            # Map reason
            reason_map = {
                'duplicate': RefundReasonEnum.DUPLICATE,
                'fraud': RefundReasonEnum.FRAUDULENT,
                'request': RefundReasonEnum.REQUESTED_BY_CUSTOMER,
                'defective': RefundReasonEnum.PRODUCT_DEFECTIVE,
                'not_received': RefundReasonEnum.PRODUCT_NOT_RECEIVED
            }
            refund_reason = reason_map.get(reason, RefundReasonEnum.OTHER)
            
            # Create refund record
            refund = refund_repo.create_refund(
                payment_id=payment_id,
                amount=refund_amount,
                reason=refund_reason,
                reason_description=reason,
                created_by=created_by
            )
            
            # Process with gateway
            payment_method = payment.payment_method.value if payment.payment_method else 'credit_card'
            gateway = self.get_gateway(payment_method)
            
            gateway_result = gateway.refund_payment(
                gateway_payment_id=payment.gateway_payment_id,
                amount=refund_amount,
                reason=reason
            )
            
            if gateway_result.get('success'):
                refund_repo.update_status(
                    refund.id,
                    RefundStatusEnum.COMPLETED,
                    gateway_refund_id=gateway_result.get('gateway_refund_id'),
                    gateway_response=gateway_result.get('response')
                )
                
                # Update payment status
                total_refunded_after = refund_repo.get_total_refunded(payment_id)
                if total_refunded_after >= payment.amount:
                    payment_repo.update_status(payment_id, PaymentStatusEnum.REFUNDED)
                else:
                    payment_repo.update_status(payment_id, PaymentStatusEnum.PARTIALLY_REFUNDED)
                
                return {
                    'success': True,
                    'refund_id': refund.id,
                    'amount': refund_amount,
                    'status': 'completed'
                }
            else:
                refund_repo.update_status(
                    refund.id,
                    RefundStatusEnum.FAILED,
                    gateway_response={'error': gateway_result.get('error')}
                )
                
                return {
                    'success': False,
                    'refund_id': refund.id,
                    'error': gateway_result.get('error')
                }
    
    def get_payment_details(self, payment_id: str) -> Optional[Dict]:
        """Get payment details with refunds"""
        with get_db() as db:
            payment_repo = PaymentRepository(db)
            refund_repo = RefundRepository(db)
            
            payment = payment_repo.find_by_id(payment_id)
            if not payment:
                return None
            
            refunds = refund_repo.find_by_payment_id(payment_id)
            total_refunded = sum(r.amount for r in refunds if r.status == RefundStatusEnum.COMPLETED)
            
            return {
                'payment': payment.to_dict(),
                'refunds': [r.to_dict() for r in refunds],
                'total_refunded': total_refunded,
                'refundable_amount': payment.amount - total_refunded
            }