import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from app import app

with app.test_client() as client:
    # Get CSRF token from login page
    response = client.get('/auth/login')
    print(f'Login page: {response.status_code}')
    print(f'Login page content: {response.get_data(as_text=True)[:500]}')
    
    # Extract CSRF token from the page
    import re
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    if csrf_match:
        csrf_token = csrf_match.group(1)
        print(f'Login CSRF token: {csrf_token[:20]}...')
    else:
        print('No CSRF token found in login page!')
        # Try alternative pattern
        csrf_match = re.search(r'csrf_token["\']?\s*[:=]\s*["\']([^"\']+)', response.get_data(as_text=True))
        if csrf_match:
            csrf_token = csrf_match.group(1)
            print(f'Login CSRF token (alt): {csrf_token[:20]}...')
        else:
            print('Still no CSRF token found')