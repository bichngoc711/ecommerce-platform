 
import stripe
from typing import Dict, Any, Optional
from .base_gateway import BasePaymentGateway
import os

class StripeGateway(BasePaymentGateway):
    
    def __init__(self):
        stripe.api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_...')
        self.webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET', 'whsec_...')
    
    def process_payment(self, amount: float, currency: str, payment_method: str,
                        metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process payment via Stripe"""
        try:
            # Amount in cents
            amount_cents = int(amount * 100)
            
            payment_intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency=currency.lower(),
                payment_method=payment_method,
                confirmation_method='manual',
                confirm=True,
                metadata=metadata or {}
            )
            
            if payment_intent.status == 'succeeded':
                return {
                    'success': True,
                    'gateway_payment_id': payment_intent.id,
                    'status': 'completed',
                    'response': payment_intent.to_dict()
                }
            elif payment_intent.status == 'requires_action':
                return {
                    'success': False,
                    'requires_action': True,
                    'client_secret': payment_intent.client_secret,
                    'gateway_payment_id': payment_intent.id,
                    'status': 'pending'
                }
            else:
                return {
                    'success': False,
                    'gateway_payment_id': payment_intent.id,
                    'status': payment_intent.status,
                    'error': 'Payment not completed'
                }
                
        except stripe.error.CardError as e:
            return {
                'success': False,
                'error': e.error.message,
                'code': e.error.code
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def refund_payment(self, gateway_payment_id: str, amount: Optional[float] = None,
                       reason: str = None) -> Dict[str, Any]:
        """Refund payment via Stripe"""
        try:
            refund_params = {
                'payment_intent': gateway_payment_id
            }
            
            if amount:
                refund_params['amount'] = int(amount * 100)
            
            if reason:
                refund_params['reason'] = 'requested_by_customer'
            
            refund = stripe.Refund.create(**refund_params)
            
            return {
                'success': True,
                'gateway_refund_id': refund.id,
                'amount': refund.amount / 100,
                'status': refund.status,
                'response': refund.to_dict()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        """Verify Stripe webhook signature"""
        try:
            stripe.Webhook.construct_event(
                payload, signature, self.webhook_secret
            )
            return True
        except:
            return False
    
    def get_payment_status(self, gateway_payment_id: str) -> Dict[str, Any]:
        """Get payment status from Stripe"""
        try:
            payment_intent = stripe.PaymentIntent.retrieve(gateway_payment_id)
            return {
                'success': True,
                'status': payment_intent.status,
                'response': payment_intent.to_dict()
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }