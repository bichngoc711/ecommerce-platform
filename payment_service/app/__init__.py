from flask import Flask
from flask_cors import CORS
from infrastructure.database import init_db
import threading
import consul
import socket

app = Flask(__name__)
CORS(app)

init_db()

import api.payment_api
import api.webhook_api
import api.refund_api

def register_with_consul():
    import time
    time.sleep(5)
    try:
        c = consul.Consul(host='discovery_service', port=8500)
        service_id = f"payment_service_{socket.gethostname()}"
        c.agent.service.register(
            name='payment_service',
            service_id=service_id,
            address='payment_service',
            port=8006,
            check=consul.Check.http(
                url='http://payment_service:8006/health',
                interval='10s',
                timeout='5s',
                deregister='30s'
            ),
            tags=['payment', 'ecommerce', 'v1']
        )
        print(f"Registered {service_id} with Consul")
    except Exception as e:
        print(f"Failed to register with Consul: {e}")

threading.Thread(target=register_with_consul, daemon=True).start()

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'healthy', 'service': 'payment_service'}, 200