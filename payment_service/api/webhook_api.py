from flask import request, jsonify
from app import app
from infrastructure.database import get_db
from infrastructure.repositories.payment_repository import PaymentRepository
from infrastructure.models.payment_model import PaymentStatusEnum
import json

@app.route('/api/webhooks/stripe', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhooks"""
    payload = request.data
    sig_header = request.headers.get('Stripe-Signature')
    
    # Verify and process webhook
    try:
        import stripe
        event = stripe.Webhook.construct_event(
            payload, sig_header, 'whsec_your_webhook_secret'
        )
        
        with get_db() as db:
            repo = PaymentRepository(db)
            
            if event['type'] == 'payment_intent.succeeded':
                payment_intent = event['data']['object']
                gateway_payment_id = payment_intent['id']
                
                payment = repo.find_by_gateway_payment_id(gateway_payment_id)
                if payment:
                    repo.update_status(
                        payment.id,
                        PaymentStatusEnum.COMPLETED,
                        gateway_response=payment_intent
                    )
            
            elif event['type'] == 'payment_intent.payment_failed':
                payment_intent = event['data']['object']
                gateway_payment_id = payment_intent['id']
                
                payment = repo.find_by_gateway_payment_id(gateway_payment_id)
                if payment:
                    repo.update_status(
                        payment.id,
                        PaymentStatusEnum.FAILED,
                        gateway_response=payment_intent
                    )
        
        return jsonify({'received': True}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/webhooks/paypal', methods=['POST'])
def paypal_webhook():
    """Handle PayPal webhooks"""
    payload = request.get_json()
    
    with get_db() as db:
        repo = PaymentRepository(db)
        
        event_type = payload.get('event_type')
        resource = payload.get('resource', {})
        
        if event_type == 'PAYMENT.CAPTURE.COMPLETED':
            gateway_payment_id = resource.get('supplementary_data', {}).get('related_ids', {}).get('order_id')
            
            if gateway_payment_id:
                payment = repo.find_by_gateway_payment_id(gateway_payment_id)
                if payment:
                    repo.update_status(
                        payment.id,
                        PaymentStatusEnum.COMPLETED,
                        gateway_response=payload
                    )
        
        elif event_type == 'PAYMENT.CAPTURE.DENIED':
            gateway_payment_id = resource.get('supplementary_data', {}).get('related_ids', {}).get('order_id')
            
            if gateway_payment_id:
                payment = repo.find_by_gateway_payment_id(gateway_payment_id)
                if payment:
                    repo.update_status(
                        payment.id,
                        PaymentStatusEnum.FAILED,
                        gateway_response=payload
                    )
    
    return jsonify({'received': True}), 200

@app.route('/api/webhooks/momo', methods=['POST'])
def momo_webhook():
    """Handle MoMo webhooks"""
    payload = request.get_json()
    
    with get_db() as db:
        repo = PaymentRepository(db)
        
        result_code = payload.get('resultCode')
        order_id = payload.get('orderId')
        
        if order_id:
            # Find payment by order_id in metadata
            payments = repo.find_all()
            payment = None
            for p in payments:
                if p.metadata and p.metadata.get('order_id') == order_id:
                    payment = p
                    break
            
            if payment:
                if result_code == 0:
                    repo.update_status(
                        payment.id,
                        PaymentStatusEnum.COMPLETED,
                        gateway_response=payload
                    )
                else:
                    repo.update_status(
                        payment.id,
                        PaymentStatusEnum.FAILED,
                        gateway_response=payload
                    )
    
    return jsonify({'received': True}), 200