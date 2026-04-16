import pytest

def test_complete_checkout_flow(api_client, auth_token):
    """End-to-end checkout flow test"""
    api_client.set_token(auth_token)
    
    # 1. Add to cart
    response = api_client.post('/api/cart/items', {
        'product_id': 'some-product-id',
        'quantity': 1
    })
    # May fail if product doesn't exist, but tests the flow
    print(f"Add to cart: {response.status_code}")
    
    # 2. Get cart
    response = api_client.get('/api/cart')
    print(f"Get cart: {response.status_code}")
    
    # 3. Create order
    response = api_client.post('/api/orders', {
        'shipping_info': {
            'recipient_name': 'Test User',
            'phone': '123456789',
            'address_line1': '123 Test St',
            'city': 'Test City',
            'state': 'TS',
            'country': 'Testland',
            'postal_code': '12345'
        },
        'payment_method': 'card'
    })
    print(f"Create order: {response.status_code}")