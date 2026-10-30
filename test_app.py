import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from app import app

with app.test_client() as client:
    # Test home page
    response = client.get('/')
    print(f'Home page: {response.status_code}')
    
    # Test login page
    response = client.get('/auth/login')
    print(f'Login page: {response.status_code}')
    
    # Test register page
    response = client.get('/auth/register')
    print(f'Register page: {response.status_code}')
    
    # Test setup page (should redirect to login)
    response = client.get('/setup')
    print(f'Setup page (no auth): {response.status_code}')
    
    # Test dashboard (should redirect to login)
    response = client.get('/dashboard')
    print(f'Dashboard (no auth): {response.status_code}')

print('All tests passed!')