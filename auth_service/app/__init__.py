from flask import Flask
from flask_cors import CORS
from infrastructure.database import init_db

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()

# Import routes
import api.login
import api.register
import api.profile

@app.route('/health', methods=['GET'])
def health():
    return {'status': 'healthy', 'service': 'auth_service'}, 200