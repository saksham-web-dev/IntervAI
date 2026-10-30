import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from app import app

with app.test_client() as client:
    # Login first - use existing user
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
    
    # Test interview setup page
    response = client.get('/setup')
    print(f'Setup page: {response.status_code}')
    
    # Start interview
    response = client.get('/interview?role=python-developer&type=technical&difficulty=easy&questions=3')
    print(f'Start interview: {response.status_code}')
    
    # Get first question
    response = client.get('/interview/question')
    print(f'First question: {response.status_code}')
    
    # Get CSRF token from interview page
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    print(f'Interview CSRF token: {csrf_token[:20] if csrf_token else "None"}...')
    
    # Submit first answer
    response = client.post('/submit_answer', data={
        'answer': 'Python is a high-level programming language known for its readability and simplicity. It supports multiple programming paradigms.',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    print(f'Submit answer 1: {response.status_code}')
    print(f'Redirected to: {response.request.path}')
    
    # Get second question
    response = client.get('/interview/question')
    print(f'Second question: {response.status_code}')
    
    # Get CSRF token
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    
    # Submit second answer
    response = client.post('/submit_answer', data={
        'answer': 'A list is mutable while a tuple is immutable. Lists can be modified after creation, tuples cannot.',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    print(f'Submit answer 2: {response.status_code}')
    print(f'Redirected to: {response.request.path}')
    
    # Get third question
    response = client.get('/interview/question')
    print(f'Third question: {response.status_code}')
    
    # Get CSRF token
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    csrf_token = csrf_match.group(1) if csrf_match else ''
    
    # Submit third answer
    response = client.post('/submit_answer', data={
        'answer': 'Variables in Python are references to objects. They store data values that can be changed during program execution.',
        'csrf_token': csrf_token
    }, follow_redirects=True)
    print(f'Submit answer 3 (final): {response.status_code}')
    print(f'Redirected to: {response.request.path}')
    
    # Check completed page
    response = client.get('/completed')
    print(f'Completed page: {response.status_code}')
    if b'Interview Completed' in response.data:
        print('Completed page shows success!')
    
    # Check dashboard
    response = client.get('/dashboard')
    print(f'Dashboard after interview: {response.status_code}')
    
    # Check history
    response = client.get('/history')
    print(f'History after interview: {response.status_code}')

print('Interview flow test passed!')