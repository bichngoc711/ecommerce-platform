import pytest

def test_get_products(api_client):
    """Test getting products list"""
    response = api_client.get('/api/products/')
    assert response.status_code == 200
    data = response.json()
    assert 'results' in data or isinstance(data, list)

def test_get_product_detail(api_client):
    """Test getting product detail"""
    # First get a product
    response = api_client.get('/api/products/')
    if response.status_code == 200:
        products = response.json().get('results', response.json())
        if products:
            product_id = products[0]['id']
            response = api_client.get(f'/api/products/{product_id}/')
            assert response.status_code == 200

def test_search_products(api_client):
    """Test searching products"""
    response = api_client.get('/api/products/search/?q=phone')
    assert response.status_code == 200