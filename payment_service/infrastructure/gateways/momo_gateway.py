import hashlib
import hmac
import requests
import uuid
from typing import Dict, Any, Optional
from .base_gateway import BasePaymentGateway
import os

class MoMoGateway(BasePaymentGateway):
    
    def __init__(self):
        self.partner_code = os.getenv('MOMO_PARTNER_CODE', '')
        self.access_key = os.getenv('MOMO_ACCESS_KEY', '')
        self.secret_key = os.getenv('MOMO_SECRET_KEY', '')
        self.api_url = os.getenv('MOMO_API_URL', 'https://test-payment.momo.vn')
    
    def _generate_signature(self, data: Dict[str, Any]) -> str:
        """Generate MoMo signature"""
        raw_signature = f"accessKey={self.access_key}&amount={data['amount']}&extraData={data.get('extraData', '')}&ipnUrl={data['ipnUrl']}&orderId={data['orderId']}&orderInfo={data['orderInfo']}&partnerCode={self.partner_code}&redirectUrl={data['redirectUrl']}&requestId={data['requestId']}&requestType={data['requestType']}"
        
        return hmac.new(
            self.secret_key.encode(),
            raw_signature.encode(),
            hashlib.sha256
        ).hexdigest()
    
    def process_payment(self, amount: float, currency: str, payment_method: str,
                        metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process payment via MoMo"""
        try:
            request_id = str(uuid.uuid4())
            order_id = metadata.get('order_id', str(uuid.uuid4()))
            
            payment_data = {
                'partnerCode': self.partner_code,
                'accessKey': self.access_key,
                'requestId': request_id,
                'amount': str(int(amount)),
                'orderId': order_id,
                'orderInfo': metadata.get('description', 'Payment for order'),
                'redirectUrl': metadata.get('redirect_url', 'http://localhost/return'),
                'ipnUrl': metadata.get('webhook_url', 'http://payment_service:8006/api/webhooks/momo'),
                'extraData': '',
                'requestType': 'captureWallet',
                'lang': 'en'
            }
            
            payment_data['signature'] = self._generate_signature(payment_data)
            
            response = requests.post(
                f"{self.api_url}/v2/gateway/api/create",
                json=payment_data
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('resultCode') == 0:
                    return {
                        'success': True,
                        'gateway_payment_id': request_id,
                        'pay_url': result.get('payUrl'),
                        'qr_code_url': result.get('qrCodeUrl'),
                        'status': 'pending',
                        'response': result
                    }
                else:
                    return {
                        'success': False,
                        'error': result.get('message', 'Payment failed'),
                        'response': result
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
        """Refund payment via MoMo"""
        try:
            request_id = str(uuid.uuid4())
            
            refund_data = {
                'partnerCode': self.partner_code,
                'accessKey': self.access_key,
                'requestId': request_id,
                'orderId': gateway_payment_id,
                'amount': str(int(amount)) if amount else '0',
                'transId': '',  # Get from original transaction
                'requestType': 'refund',
                'description': reason or 'Refund'
            }
            
            refund_data['signature'] = self._generate_signature(refund_data)
            
            response = requests.post(
                f"{self.api_url}/v2/gateway/api/refund",
                json=refund_data
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('resultCode') == 0:
                    return {
                        'success': True,
                        'gateway_refund_id': request_id,
                        'status': 'completed',
                        'response': result
                    }
                else:
                    return {
                        'success': False,
                        'error': result.get('message', 'Refund failed'),
                        'response': result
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
    
    def verify_webhook(self, payload: Dict[str, Any], signature: str) -> bool:
        """Verify MoMo webhook signature"""
        expected_signature = self._generate_signature(payload)
        return signature == expected_signature
    
    def get_payment_status(self, gateway_payment_id: str) -> Dict[str, Any]:
        """Get payment status from MoMo"""
        try:
            request_id = str(uuid.uuid4())
            
            status_data = {
                'partnerCode': self.partner_code,
                'accessKey': self.access_key,
                'requestId': request_id,
                'orderId': gateway_payment_id,
                'requestType': 'transactionStatus'
            }
            
            status_data['signature'] = self._generate_signature(status_data)
            
            response = requests.post(
                f"{self.api_url}/v2/gateway/api/query",
                json=status_data
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'status': 'completed' if result.get('resultCode') == 0 else 'failed',
                    'response': result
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