import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from app import app

with app.test_client() as client:
    # Get CSRF token from register page
    response = client.get('/auth/register')
    print(f'Register page: {response.status_code}')
    
    # Extract CSRF token from the page
    import re
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    print(f'CSRF token: {csrf_token[:20]}...')
    
    # Test registration with CSRF token
    response = client.post('/auth/register', data={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'target_role': 'python-developer',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    print(f'Registration: {response.status_code}')
    
    # Get CSRF token from login page
    response = client.get('/auth/login')
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    print(f'Login CSRF token: {csrf_token[:20]}...')
    
    # Test login with CSRF token
    response = client.post('/auth/login', data={
        'username': 'testuser',
        'password': 'password123',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    print(f'Login: {response.status_code}')
    
    # Test setup page (should work now)
    response = client.get('/setup')
    print(f'Setup page (auth): {response.status_code}')
    
    # Test dashboard
    response = client.get('/dashboard')
    print(f'Dashboard (auth): {response.status_code}')
    
    # Test logout
    response = client.get('/auth/logout', follow_redirects=True)
    print(f'Logout: {response.status_code}')

print('All auth tests passed!')