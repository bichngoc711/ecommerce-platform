from flask import request, jsonify
from app import app
from domain.stock import Stock, StockStatus
from domain.warehouse import Warehouse, WarehouseAddress
from infrastructure.redis_client import RedisClient
import uuid

redis_client = RedisClient()

def init_mock_data():
    """Initialize mock data"""
    warehouses = redis_client.get_all_warehouses()
    if not warehouses:
        addr = WarehouseAddress(street="123 Main St", city="HCMC", state="HCMC", 
                                country="Vietnam", postal_code="70000", phone="123456789")
        main = Warehouse(id=str(uuid.uuid4()), name="Main Warehouse", code="WH001", 
                         address=addr, is_primary=True, capacity=10000)
        redis_client.save_warehouse(main)
        
        # Sample stocks
        for pid, qty in [('prod_001', 50), ('prod_002', 30), ('prod_003', 20)]:
            stock = Stock(id=str(uuid.uuid4()), product_id=pid, warehouse_id=main.id,
                          sku=f"SKU-{pid}", quantity=qty)
            redis_client.save_stock(stock)

init_mock_data()

@app.route('/api/inventory/stocks/<product_id>', methods=['GET'])
def get_product_stock(product_id):
    variant_id = request.args.get('variant_id')
    stocks = redis_client.get_stocks_by_product(product_id, variant_id)
    total = redis_client.get_total_available_stock(product_id, variant_id)
    return jsonify({
        'product_id': product_id,
        'stocks': [s.to_dict() for s in stocks],
        'total_available': total,
        'in_stock': total > 0
    }), 200

@app.route('/api/inventory/stocks/<product_id>/check', methods=['GET'])
def check_stock(product_id):
    qty = int(request.args.get('quantity', 1))
    variant_id = request.args.get('variant_id')
    total = redis_client.get_total_available_stock(product_id, variant_id)
    return jsonify({'available': total >= qty, 'quantity': total}), 200