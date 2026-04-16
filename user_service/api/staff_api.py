from flask import request, jsonify
from app import app

@app.route('/api/staff/health', methods=['GET'])
def staff_health():
    return {'status': 'ok'}, 200