from flask import Flask
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Import routes
import api.cart_api
import api.coupon_api

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'healthy', 'service': 'cart_service'}, 200