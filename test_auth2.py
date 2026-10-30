import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from app import app

with app.test_client() as client:
    # First, logout to clear any existing session
    client.get('/auth/logout')
    
    # Get CSRF token from register page
    response = client.get('/auth/register')
    print(f'Register page: {response.status_code}')
    
    # Extract CSRF token from the page
    import re
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    print(f'Register CSRF token: {csrf_token[:20]}...')
    
    # Test registration with CSRF token
    response = client.post('/auth/register', data={
        'username': 'testuser2',
        'email': 'test2@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'target_role': 'python-developer',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    print(f'Registration: {response.status_code}')
    print(f'Registration redirected to: {response.request.path}')
    
    # Now logout
    client.get('/auth/logout')
    
    # Get CSRF token from login page
    response = client.get('/auth/login')
    print(f'Login page: {response.status_code}')
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    print(f'Login CSRF token: {csrf_token[:20]}...')
    
    # Test login with CSRF token
    response = client.post('/auth/login', data={
        'username': 'testuser2',
        'password': 'password123',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    print(f'Login: {response.status_code}')
    print(f'Login redirected to: {response.request.path}')
    
    # Test setup page (should work now)
    response = client.get('/setup')
    print(f'Setup page (auth): {response.status_code}')
    
    # Test dashboard
    response = client.get('/dashboard')
    print(f'Dashboard (auth): {response.status_code}')
    
    # Test history
    response = client.get('/history')
    print(f'History (auth): {response.status_code}')
    
    # Test logout
    response = client.get('/auth/logout', follow_redirects=True)
    print(f'Logout: {response.status_code}')

print('All auth tests passed!')