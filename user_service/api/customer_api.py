from flask import request, jsonify
from app import app
from infrastructure.database import get_db
from infrastructure.repositories.customer_repository import CustomerRepository
from infrastructure.repositories.address_repository import AddressRepository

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

@app.route('/api/customers/profile', methods=['GET'])
def get_profile():
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        repo = CustomerRepository(db)
        customer = repo.find_by_user_id(user_id)
        
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        
        address_repo = AddressRepository(db)
        addresses = address_repo.find_by_user_id(user_id)
        
        customer_dict = customer.to_dict()
        customer_dict['addresses'] = [addr.to_dict() for addr in addresses]
        
        return jsonify({'customer': customer_dict}), 200

@app.route('/api/customers/addresses', methods=['GET'])
def get_addresses():
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    with get_db() as db:
        repo = AddressRepository(db)
        addresses = repo.find_by_user_id(user_id)
        return jsonify({'addresses': [addr.to_dict() for addr in addresses]}), 200

@app.route('/api/customers/addresses', methods=['POST'])
def create_address():
    user_id = get_user_id_from_token()
    if not user_id:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    required_fields = ['full_name', 'phone', 'address_line1', 'city', 'state', 'country', 'postal_code']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    with get_db() as db:
        repo = AddressRepository(db)
        address = repo.create_address(user_id, data)
        return jsonify({'message': 'Address created', 'address': address.to_dict()}), 201