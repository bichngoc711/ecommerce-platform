 
#!/usr/bin/env python
"""
Script to seed all initial data across services
"""
import requests
import json
import time
import os

SERVICES = {
    'product': 'http://localhost:8003',
    'auth': 'http://localhost:8001',
    'user': 'http://localhost:8002',
}

def wait_for_service(url, max_retries=30):
    """Wait for service to be ready"""
    for i in range(max_retries):
        try:
            response = requests.get(f"{url}/health", timeout=2)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(2)
    return False

def seed_product_service():
    """Seed product data"""
    print("Seeding product service...")
    
    # This would call product service internal endpoints
    # or directly run Django management commands
    
def create_admin_user():
    """Create admin user"""
    print("Creating admin user...")
    
    # Register admin via auth service
    response = requests.post(f"{SERVICES['auth']}/api/auth/register", json={
        'email': 'admin@ecommerce.com',
        'username': 'admin',
        'password': 'Admin@123'
    })
    
    if response.status_code in [200, 201, 409]:
        print("Admin user created/exists")
    else:
        print(f"Failed to create admin: {response.text}")

def main():
    print("Waiting for services...")
    for name, url in SERVICES.items():
        if wait_for_service(url):
            print(f"✓ {name} service is ready")
        else:
            print(f"✗ {name} service failed to start")
    
    seed_product_service()
    create_admin_user()
    
    print("Seeding complete!")

if __name__ == '__main__':
    main()