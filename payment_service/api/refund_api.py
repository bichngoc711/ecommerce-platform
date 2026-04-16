 
from flask import request, jsonify
from app import app
from services.payment_service import PaymentService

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

@app.route('/api/payments/<payment_id>/refund', methods=['POST'])
def create_refund(payment_id):
    """Create a refund"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    amount = data.get('amount')
    reason = data.get('reason')
    
    result = payment_service.process_refund(
        payment_id=payment_id,
        amount=amount,
        reason=reason,
        created_by=user_id
    )
    
    if result['success']:
        return jsonify(result), 200
    else:
        return jsonify(result), 400

@app.route('/api/refunds/<refund_id>', methods=['GET'])
def get_refund(refund_id):
    """Get refund details"""
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        from infrastructure.repositories.refund_repository import RefundRepository
        repo = RefundRepository(db)
        refund = repo.find_by_id(refund_id)
        
        if not refund:
            return jsonify({'error': 'Refund not found'}), 404
        
        return jsonify({'refund': refund.to_dict()}), 200