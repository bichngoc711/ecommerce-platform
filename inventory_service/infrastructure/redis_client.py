import redis
import json
from typing import Optional, List

class RedisClient:
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._client = redis.Redis(
                host='redis',
                port=6379,
                db=3,
                decode_responses=True
            )
    
    def get_client(self):
        return self._client
    
    # ============ Warehouse ============
    def save_warehouse(self, warehouse) -> bool:
        try:
            key = f"warehouse:{warehouse.id}"
            self._client.set(key, json.dumps(warehouse.to_dict()))
            self._client.sadd("warehouses", warehouse.id)
            return True
        except Exception as e:
            print(f"Error: {e}")
            return False
    
    def get_warehouse(self, warehouse_id: str):
        try:
            data = self._client.get(f"warehouse:{warehouse_id}")
            if data:
                from domain.warehouse import Warehouse
                return Warehouse.from_dict(json.loads(data))
            return None
        except:
            return None
    
    def get_all_warehouses(self) -> List:
        warehouses = []
        try:
            ids = self._client.smembers("warehouses")
            for id in ids:
                w = self.get_warehouse(id)
                if w:
                    warehouses.append(w)
        except:
            pass
        return warehouses
    
    # ============ Stock ============
    def save_stock(self, stock) -> bool:
        try:
            key = f"stock:{stock.id}"
            self._client.set(key, json.dumps(stock.to_dict()))
            self._client.sadd(f"product_stocks:{stock.product_id}", stock.id)
            return True
        except:
            return False
    
    def get_stock(self, stock_id: str):
        try:
            data = self._client.get(f"stock:{stock_id}")
            if data:
                from domain.stock import Stock, StockStatus
                d = json.loads(data)
                return Stock(
                    id=d['id'], product_id=d['product_id'], variant_id=d.get('variant_id'),
                    warehouse_id=d['warehouse_id'], sku=d['sku'], quantity=d['quantity'],
                    reserved_quantity=d.get('reserved_quantity', 0), status=StockStatus(d['status'])
                )
            return None
        except:
            return None
    
    def get_stocks_by_product(self, product_id: str, variant_id: Optional[str] = None) -> List:
        stocks = []
        try:
            ids = self._client.smembers(f"product_stocks:{product_id}")
            for id in ids:
                s = self.get_stock(id)
                if s and (variant_id is None or s.variant_id == variant_id):
                    stocks.append(s)
        except:
            pass
        return stocks
    
    def get_total_available_stock(self, product_id: str, variant_id: Optional[str] = None) -> int:
        stocks = self.get_stocks_by_product(product_id, variant_id)
        return sum(s.get_available_quantity() for s in stocks)
    
    # ============ Reservation ============
    def save_reservation(self, reservation) -> bool:
        try:
            key = f"reservation:{reservation.id}"
            ttl = int((reservation.expires_at - reservation.created_at).total_seconds())
            self._client.setex(key, ttl, json.dumps(reservation.to_dict()))
            self._client.sadd(f"order_reservations:{reservation.order_id}", reservation.id)
            return True
        except:
            return False
    
    def get_reservation(self, reservation_id: str):
        try:
            data = self._client.get(f"reservation:{reservation_id}")
            if data:
                from domain.reservation import Reservation, ReservationStatus
                d = json.loads(data)
                return Reservation(
                    id=d['id'], order_id=d['order_id'], product_id=d['product_id'],
                    variant_id=d.get('variant_id'), warehouse_id=d['warehouse_id'],
                    quantity=d['quantity'], status=ReservationStatus(d['status'])
                )
            return None
        except:
            return None
    
    def delete_reservation(self, reservation_id: str) -> bool:
        try:
            r = self.get_reservation(reservation_id)
            if r:
                self._client.srem(f"order_reservations:{r.order_id}", reservation_id)
            self._client.delete(f"reservation:{reservation_id}")
            return True
        except:
            return False