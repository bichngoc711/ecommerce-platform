import pytest

def test_register(api_client):
    """Test user registration"""
    response = api_client.post('/api/auth/register', {
        'email': 'test@example.com',
        'username': 'testuser',
        'password': 'Test@123'
    })
    assert response.status_code in [200, 201, 409]

def test_login(api_client):
    """Test user login"""
    response = api_client.post('/api/auth/login', {
        'email': 'admin@ecommerce.com',
        'password': 'Admin@123'
    })
    assert response.status_code == 200
    assert 'access_token' in response.json()

def test_invalid_login(api_client):
    """Test invalid login"""
    response = api_client.post('/api/auth/login', {
        'email': 'wrong@example.com',
        'password': 'wrong'
    })
    assert response.status_code == 401