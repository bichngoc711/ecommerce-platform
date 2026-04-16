from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'healthy', 'service': 'inventory_service'}, 200

# Import routes
import api.stock_api
import api.warehouse_api
import api.internal_api