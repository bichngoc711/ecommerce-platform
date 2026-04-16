 
from flask import request, jsonify
from app import app
from services.payment_service import PaymentService
from infrastructure.database import get_db
from infrastructure.repositories.payment_repository import PaymentRepository

payment_service = PaymentService()

def get_user_id_from_token() -> str:
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    
    try:
        import requests
        response = requests.get(
            'http://auth_service:8001/api/auth/verify',
            headers={'Authorization': auth_header},
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            return data.get('user', {}).get('id')
    except:
        pass
    
    return request.headers.get('X-User-ID')

@app.route('/api/payments', methods=['GET'])
def get_payments():
    """Get user's payments"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    skip = (page - 1) * limit
    
    with get_db() as db:
        repo = PaymentRepository(db)
        payments = repo.find_by_user_id(user_id, skip, limit)
        
        return jsonify({
            'payments': [p.to_dict() for p in payments],
            'page': page,
            'limit': limit
        }), 200

@app.route('/api/payments/<payment_id>', methods=['GET'])
def get_payment(payment_id):
    """Get payment details"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    details = payment_service.get_payment_details(payment_id)
    
    if not details:
        return jsonify({'error': 'Payment not found'}), 404
    
    if details['payment']['user_id'] != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify(details), 200

@app.route('/api/payments/process', methods=['POST'])
def process_payment():
    """Process a new payment"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    
    required_fields = ['amount', 'payment_method']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    result = payment_service.process_payment(
        user_id=user_id,
        amount=data['amount'],
        payment_method=data['payment_method'],
        order_id=data.get('order_id'),
        currency=data.get('currency', 'USD'),
        description=data.get('description'),
        metadata=data.get('metadata')
    )
    
    if result['success']:
        return jsonify(result), 201
    else:
        return jsonify(result), 400

@app.route('/api/payments/<payment_id>/cancel', methods=['POST'])
def cancel_payment(payment_id):
    """Cancel pending payment"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        repo = PaymentRepository(db)
        payment = repo.find_by_id(payment_id)
        
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        from infrastructure.models.payment_model import PaymentStatusEnum
        if payment.status not in [PaymentStatusEnum.PENDING, PaymentStatusEnum.PROCESSING]:
            return jsonify({'error': 'Payment cannot be cancelled'}), 400
        
        repo.update_status(payment_id, PaymentStatusEnum.CANCELLED)
        
        return jsonify({'message': 'Payment cancelled'}), 200