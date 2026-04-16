 
import pytest
import requests
import os

BASE_URL = os.environ.get('TEST_BASE_URL', 'http://localhost')

@pytest.fixture
def api_client():
    """HTTP client for API testing"""
    class APIClient:
        def __init__(self, base_url):
            self.base_url = base_url
            self.token = None
        
        def set_token(self, token):
            self.token = token
        
        def _headers(self):
            headers = {'Content-Type': 'application/json'}
            if self.token:
                headers['Authorization'] = f'Bearer {self.token}'
            return headers
        
        def get(self, path):
            return requests.get(f"{self.base_url}{path}", headers=self._headers())
        
        def post(self, path, data=None):
            return requests.post(f"{self.base_url}{path}", json=data, headers=self._headers())
        
        def put(self, path, data=None):
            return requests.put(f"{self.base_url}{path}", json=data, headers=self._headers())
        
        def delete(self, path):
            return requests.delete(f"{self.base_url}{path}", headers=self._headers())
    
    return APIClient(BASE_URL)

@pytest.fixture
def auth_token(api_client):
    """Get authentication token"""
    response = api_client.post('/api/auth/login', {
        'email': 'admin@ecommerce.com',
        'password': 'Admin@123'
    })
    if response.status_code == 200:
        return response.json().get('access_token')
    return None