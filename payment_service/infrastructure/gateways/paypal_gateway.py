 
import requests
from typing import Dict, Any, Optional
from .base_gateway import BasePaymentGateway
import os
import base64

class PayPalGateway(BasePaymentGateway):
    
    def __init__(self):
        self.client_id = os.getenv('PAYPAL_CLIENT_ID', '')
        self.client_secret = os.getenv('PAYPAL_CLIENT_SECRET', '')
        self.api_url = os.getenv('PAYPAL_API_URL', 'https://api-m.sandbox.paypal.com')
        self.access_token = None
    
    def _get_access_token(self) -> str:
        """Get PayPal access token"""
        if self.access_token:
            return self.access_token
        
        auth = base64.b64encode(f"{self.client_id}:{self.client_secret}".encode()).decode()
        response = requests.post(
            f"{self.api_url}/v1/oauth2/token",
            headers={
                'Authorization': f'Basic {auth}',
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            data={'grant_type': 'client_credentials'}
        )
        
        if response.status_code == 200:
            self.access_token = response.json()['access_token']
            return self.access_token
        
        raise Exception("Failed to get PayPal access token")
    
    def process_payment(self, amount: float, currency: str, payment_method: str,
                        metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process payment via PayPal"""
        try:
            token = self._get_access_token()
            
            payment_data = {
                'intent': 'CAPTURE',
                'purchase_units': [{
                    'amount': {
                        'currency_code': currency,
                        'value': f"{amount:.2f}"
                    },
                    'description': metadata.get('description', '') if metadata else ''
                }]
            }
            
            response = requests.post(
                f"{self.api_url}/v2/checkout/orders",
                headers={
                    'Authorization': f'Bearer {token}',
                    'Content-Type': 'application/json'
                },
                json=payment_data
            )
            
            if response.status_code in [200, 201]:
                order = response.json()
                return {
                    'success': True,
                    'gateway_payment_id': order['id'],
                    'status': order['status'].lower(),
                    'approve_link': next(
                        (link['href'] for link in order['links'] if link['rel'] == 'approve'),
                        None
                    ),
                    'response': order
                }
            else:
                return {
                    'success': False,
                    'error': response.text
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def refund_payment(self, gateway_payment_id: str, amount: Optional[float] = None,
                       reason: str = None) -> Dict[str, Any]:
        """Refund payment via PayPal"""
        try:
            token = self._get_access_token()
            
            # First, capture the payment if not already captured
            capture_response = requests.post(
                f"{self.api_url}/v2/checkout/orders/{gateway_payment_id}/capture",
                headers={'Authorization': f'Bearer {token}'}
            )
            
            if capture_response.status_code not in [200, 201]:
                return {
                    'success': False,
                    'error': 'Failed to capture payment for refund'
                }
            
            capture_data = capture_response.json()
            capture_id = capture_data['purchase_units'][0]['payments']['captures'][0]['id']
            
            # Process refund
            refund_data = {}
            if amount:
                refund_data['amount'] = {
                    'currency_code': 'USD',
                    'value': f"{amount:.2f}"
                }
            
            refund_response = requests.post(
                f"{self.api_url}/v2/payments/captures/{capture_id}/refund",
                headers={'Authorization': f'Bearer {token}'},
                json=refund_data if refund_data else {}
            )
            
            if refund_response.status_code in [200, 201]:
                refund = refund_response.json()
                return {
                    'success': True,
                    'gateway_refund_id': refund['id'],
                    'status': refund['status'].lower(),
                    'response': refund
                }
            else:
                return {
                    'success': False,
                    'error': refund_response.text
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_webhook(self, payload: Dict[str, Any], signature: str) -> bool:
        """Verify PayPal webhook"""
        # PayPal webhook verification
        return True  # Implement actual verification
    
    def get_payment_status(self, gateway_payment_id: str) -> Dict[str, Any]:
        """Get payment status from PayPal"""
        try:
            token = self._get_access_token()
            response = requests.get(
                f"{self.api_url}/v2/checkout/orders/{gateway_payment_id}",
                headers={'Authorization': f'Bearer {token}'}
            )
            
            if response.status_code == 200:
                order = response.json()
                return {
                    'success': True,
                    'status': order['status'].lower(),
                    'response': order
                }
            else:
                return {
                    'success': False,
                    'error': response.text
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }