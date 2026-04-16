from flask import Flask
from flask_cors import CORS
from infrastructure.database import init_db
import threading
import consul
import socket

app = Flask(__name__)
CORS(app)

init_db()

import api.customer_api
import api.staff_api

def register_with_consul():
    import time
    time.sleep(5)
    try:
        c = consul.Consul(host='discovery_service', port=8500)
        service_id = f"user_service_{socket.gethostname()}"
        c.agent.service.register(
            name='user_service',
            service_id=service_id,
            address='user_service',
            port=8002,
            check=consul.Check.http(
                url='http://user_service:8002/health',
                interval='10s',
                timeout='5s',
                deregister='30s'
            ),
            tags=['user', 'ecommerce', 'v1']
        )
        print(f"Registered {service_id} with Consul")
    except Exception as e:
        print(f"Failed to register with Consul: {e}")

threading.Thread(target=register_with_consul, daemon=True).start()

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'healthy', 'service': 'user_service'}, 200