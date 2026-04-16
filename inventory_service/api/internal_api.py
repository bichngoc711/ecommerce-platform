from flask import request, jsonify
from app import app
from domain.reservation import Reservation
from infrastructure.redis_client import RedisClient
import uuid

redis_client = RedisClient()

@app.route('/api/inventory/internal/reserve', methods=['POST'])
def reserve_stock():
    data = request.get_json()
    order_id = data.get('order_id', 'temp')
    items = data.get('items', [])
    reservations = []
    
    for item in items:
        stocks = redis_client.get_stocks_by_product(item['product_id'], item.get('variant_id'))
        available = None
        for s in stocks:
            if s.can_fulfill(item['quantity']):
                available = s
                break
        
        if not available:
            return jsonify({'error': f"Insufficient stock for {item['product_id']}"}), 400
        
        if available.reserve(item['quantity']):
            redis_client.save_stock(available)
            res = Reservation(
                id=str(uuid.uuid4()), order_id=order_id, product_id=item['product_id'],
                variant_id=item.get('variant_id'), warehouse_id=available.warehouse_id,
                quantity=item['quantity']
            )
            redis_client.save_reservation(res)
            reservations.append(res.to_dict())
    
    return jsonify({'success': True, 'reservations': reservations}), 200

@app.route('/api/inventory/internal/reserve/<reservation_id>/commit', methods=['POST'])
def commit_reservation(reservation_id):
    res = redis_client.get_reservation(reservation_id)
    if not res:
        return jsonify({'error': 'Not found'}), 404
    
    stocks = redis_client.get_stocks_by_product(res.product_id, res.variant_id)
    for s in stocks:
        if s.warehouse_id == res.warehouse_id:
            s.commit(res.quantity)
            redis_client.save_stock(s)
            break
    
    res.commit()
    redis_client.save_reservation(res)
    return jsonify({'message': 'Committed'}), 200

@app.route('/api/inventory/internal/reserve/<reservation_id>/release', methods=['POST'])
def release_reservation(reservation_id):
    res = redis_client.get_reservation(reservation_id)
    if not res:
        return jsonify({'error': 'Not found'}), 404
    
    res.cancel()
    stocks = redis_client.get_stocks_by_product(res.product_id, res.variant_id)
    for s in stocks:
        if s.warehouse_id == res.warehouse_id:
            s.release(res.quantity)
            redis_client.save_stock(s)
            break
    
    redis_client.delete_reservation(reservation_id)
    return jsonify({'message': 'Released'}), 200