 
from flask import request, jsonify
from app import app
from infrastructure.database import get_db
from infrastructure.repositories.customer_repository import CustomerRepository
from infrastructure.repositories.staff_repository import StaffRepository
from infrastructure.repositories.admin_repository import AdminRepository
from infrastructure.models.customer_model import CustomerStatusEnum
from infrastructure.models.staff_model import StaffRoleEnum, StaffStatusEnum
from infrastructure.models.admin_model import AdminRoleEnum

def get_current_admin():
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
            user = data.get('user', {})
            if user.get('role') == 'admin':
                return user
    except:
        pass
    
    return None

def require_admin(f):
    def wrapper(*args, **kwargs):
        admin = get_current_admin()
        if not admin:
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route('/api/admin/customers', methods=['GET'])
@require_admin
def get_all_customers():
    """Get all customers (admin only)"""
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 20))
    skip = (page - 1) * limit
    
    with get_db() as db:
        repo = CustomerRepository(db)
        customers = repo.find_all(skip, limit)
        total = repo.count()
        
        return jsonify({
            'customers': [c.to_dict() for c in customers],
            'page': page,
            'limit': limit,
            'total': total
        }), 200

@app.route('/api/admin/customers/<customer_id>/status', methods=['PUT'])
@require_admin
def update_customer_status(customer_id):
    """Update customer status (admin only)"""
    data = request.get_json()
    status_str = data.get('status')
    
    if not status_str:
        return jsonify({'error': 'Status required'}), 400
    
    try:
        status = CustomerStatusEnum(status_str)
    except ValueError:
        return jsonify({'error': 'Invalid status'}), 400
    
    with get_db() as db:
        repo = CustomerRepository(db)
        customer = repo.update_status(customer_id, status)
        
        if not customer:
            return jsonify({'error': 'Customer not found'}), 404
        
        return jsonify({
            'message': 'Status updated',
            'customer': customer.to_dict()
        }), 200

@app.route('/api/admin/staff', methods=['GET'])
@require_admin

def create_staff():
    """Create new staff (admin only)"""
    data = request.get_json()
    
    required_fields = ['user_id', 'email', 'first_name', 'last_name', 'department', 'position']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400
    
    with get_db() as db:
        repo = StaffRepository(db)
        
        existing = repo.find_by_email(data['email'])
        if existing:
            return jsonify({'error': 'Email already exists'}), 409
        
        role = StaffRoleEnum(data.get('role', 'support'))
        staff = repo.create_staff(
            user_id=data['user_id'],
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            department=data['department'],
            position=data['position'],
            role=role
        )
        
        return jsonify({
            'message': 'Staff created',
            'staff': staff.to_dict()
        }), 201

@app.route('/api/admin/admins', methods=['GET'])
@require_admin
def get_all_admins():
    """Get all admins (super admin only)"""
    with get_db() as db:
        repo = AdminRepository(db)
        admins = repo.find_all()
        
        return jsonify({'admins': [a.to_dict() for a in admins]}), 200