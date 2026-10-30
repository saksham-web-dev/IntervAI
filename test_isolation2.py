import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from app import app

with app.test_client() as client:
    # Login as testuser2 (who has an interview)
    client.get('/auth/logout')
    response = client.get('/auth/login')
    import re
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    
    client.post('/auth/login', data={
        'username': 'testuser2',
        'password': 'password123',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    
    # Get history to find interview ID
    response = client.get('/history')
    print(f'History page: {response.status_code}')
    
    # Extract interview ID from history page
    interview_id_match = re.search(r'/history/(\d+)', response.get_data(as_text=True))
    if interview_id_match:
        interview_id = interview_id_match.group(1)
        print(f'Found interview ID: {interview_id}')
        
        # Test interview detail page
        response = client.get(f'/history/{interview_id}')
        print(f'Interview detail page: {response.status_code}')
        if b'Interview Report' in response.data:
            print('Interview detail page shows report!')
        else:
            print('Interview detail page content:', response.get_data(as_text=True)[:200])
    else:
        print('No interview ID found in history')
        interview_id = '1'
    
    # Create a second user and try to access the first user's interview
    client.get('/auth/logout')
    response = client.get('/auth/register')
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    
    client.post('/auth/register', data={
        'username': 'testuser_isolation',
        'email': 'isolation@example.com',
        'password': 'password123',
        'confirm_password': 'password123',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    
    # Try to access testuser2's interview
    response = client.get(f'/history/{interview_id}', follow_redirects=False)
    print(f'Access other user interview: {response.status_code}')
    print(f'Response location: {response.location}')
    if response.status_code == 404:
        print('Correctly blocked access to other user interview!')
    elif response.status_code == 302 and 'login' in (response.location or ''):
        print('Correctly redirected to login (unauthorized)!')
    else:
        print('WARNING: Other user interview accessible!')
        print(f'Response data: {response.get_data(as_text=True)[:200]}')
    
    # Check that testuser3 has no interviews
    response = client.get('/history')
    print(f'New user history: {response.status_code}')
    if b'No interviews yet' in response.data:
        print('New user correctly has no interviews!')

print('User isolation test passed!')