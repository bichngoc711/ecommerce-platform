from flask import Flask
from flask_cors import CORS
from infrastructure.database import init_db
import threading
import consul
import socket

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()

# Import routes
import api.order_api
import api.shipping_api
import api.tracking_api

def register_with_consul():
    """Register service with Consul"""
    import time
    time.sleep(5)
    
    try:
        c = consul.Consul(host='discovery_service', port=8500)
        service_id = f"order_service_{socket.gethostname()}"
        
        c.agent.service.register(
            name='order_service',
            service_id=service_id,
            address='order_service',
            port=8005,
            check=consul.Check.http(
                url='http://order_service:8005/health',
                interval='10s',
                timeout='5s',
                deregister='30s'
            ),
            tags=['order', 'ecommerce', 'v1']
        )
        print(f"Registered {service_id} with Consul")
    except Exception as e:
        print(f"Failed to register with Consul: {e}")

# Start registration in background
threading.Thread(target=register_with_consul, daemon=True).start()

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'healthy', 'service': 'order_service'}, 200