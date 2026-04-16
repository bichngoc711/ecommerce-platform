from flask import request, jsonify
from app import app
from domain.warehouse import Warehouse, WarehouseAddress
from infrastructure.redis_client import RedisClient
import uuid

redis_client = RedisClient()

@app.route('/api/warehouses', methods=['GET'])
def get_warehouses():
    warehouses = redis_client.get_all_warehouses()
    return jsonify({'warehouses': [w.to_dict() for w in warehouses]}), 200

@app.route('/api/warehouses', methods=['POST'])
def create_warehouse():
    data = request.get_json()
    addr = WarehouseAddress(
        street=data['address']['street'], city=data['address']['city'],
        state=data['address']['state'], country=data['address']['country'],
        postal_code=data['address']['postal_code'], phone=data['address'].get('phone')
    )
    wh = Warehouse(
        id=str(uuid.uuid4()), name=data['name'], code=data['code'],
        address=addr, is_active=data.get('is_active', True),
        is_primary=data.get('is_primary', False), capacity=data.get('capacity', 0)
    )
    redis_client.save_warehouse(wh)
    return jsonify({'message': 'Created', 'warehouse': wh.to_dict()}), 201