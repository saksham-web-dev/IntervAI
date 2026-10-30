import sys
import os
import re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from app import app


def get_csrf_token(client, url):
    """Helper to get CSRF token from a page."""
    response = client.get(url)
    csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
    return csrf_match.group(1) if csrf_match else ''


def register_user(client, username, email, password, target_role=None):
    """Helper to register a user."""
    csrf_token = get_csrf_token(client, '/auth/register')
    return client.post('/auth/register', data={
        'username': username,
        'email': email,
        'password': password,
        'confirm_password': password,
        'target_role': target_role or '',
        'csrf_token': csrf_token
    }, follow_redirects=True)


def login_user(client, username, password):
    """Helper to log in a user."""
    csrf_token = get_csrf_token(client, '/auth/login')
    return client.post('/auth/login', data={
        'username': username,
        'password': password,
        'csrf_token': csrf_token
    }, follow_redirects=True)


@pytest.fixture
def client():
    """Create a test client."""
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def logged_in_user(client):
    """Create and log in a test user, returning a logged-in client."""
    # Use unique username to avoid conflicts
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    username = f'testuser_{unique_id}'
    email = f'test_{unique_id}@example.com'
    password = 'password123'
    
    # Register and login
    register_user(client, username, email, password, 'python-developer')
    # Verify login worked by checking session
    response = client.get('/setup')
    if response.status_code == 302:
        # If redirected to login, manually login
        login_user(client, username, password)
    
    yield client
    
    # Cleanup - logout
    client.get('/auth/logout')


class TestAuthentication:
    """Test authentication functionality."""
    
    def test_home_page(self, client):
        """Test home page is accessible."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'IntervAI' in response.data
    
    def test_login_page(self, client):
        """Test login page is accessible."""
        response = client.get('/auth/login')
        assert response.status_code == 200
        assert b'Welcome Back' in response.data
    
    def test_register_page(self, client):
        """Test register page is accessible."""
        response = client.get('/auth/register')
        assert response.status_code == 200
        assert b'Create Your Account' in response.data
    
    def test_registration_success(self, client):
        """Test successful registration."""
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        response = register_user(client, f'newuser_{unique_id}', f'new_{unique_id}@example.com', 'password123', 'web-developer')
        
        # Registration should succeed (200 after following redirects to /setup)
        # or redirect to /setup (302 then 200)
        assert response.status_code in (200, 302)
    
    def test_registration_duplicate_username(self, client):
        """Test registration with duplicate username fails."""
        # First registration
        response = client.get('/auth/register')
        import re
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        client.post('/auth/register', data={
            'username': 'dupuser',
            'email': 'dup1@example.com',
            'password': 'password123',
            'confirm_password': 'password123',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        # Second registration with same username
        response = client.get('/auth/register')
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        response = client.post('/auth/register', data={
            'username': 'dupuser',
            'email': 'dup2@example.com',
            'password': 'password123',
            'confirm_password': 'password123',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        assert response.status_code == 400 or response.status_code == 200
        assert b'Username already taken' in response.data or b'already exists' in response.data.lower()
    
    def test_registration_password_mismatch(self, client):
        """Test registration with mismatched passwords fails."""
        response = client.get('/auth/register')
        import re
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        response = client.post('/auth/register', data={
            'username': 'mismatchuser',
            'email': 'mismatch@example.com',
            'password': 'password123',
            'confirm_password': 'differentpassword',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        assert response.status_code == 400
        assert b'Passwords do not match' in response.data
    
    def test_registration_short_password(self, client):
        """Test registration with short password fails."""
        response = client.get('/auth/register')
        import re
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        response = client.post('/auth/register', data={
            'username': 'shortpass',
            'email': 'short@example.com',
            'password': '123',
            'confirm_password': '123',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        assert response.status_code == 400
        assert b'8 characters' in response.data
    
    def test_login_success(self, client):
        """Test successful login."""
        # First register a user
        response = client.get('/auth/register')
        import re
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        client.post('/auth/register', data={
            'username': 'loginuser',
            'email': 'login@example.com',
            'password': 'password123',
            'confirm_password': 'password123',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        # Now login
        response = client.get('/auth/login')
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        response = client.post('/auth/login', data={
            'username': 'loginuser',
            'password': 'password123',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        assert response.status_code == 200
        assert b'Welcome back' in response.data or response.request.path == '/setup'
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials fails."""
        response = client.get('/auth/login')
        import re
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        response = client.post('/auth/login', data={
            'username': 'nonexistent',
            'password': 'wrongpassword',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        
        assert response.status_code == 401 or response.status_code == 200
        assert b'Invalid username or password' in response.data
    
    def test_logout(self, logged_in_user):
        """Test logout works."""
        response = logged_in_user.get('/auth/logout', follow_redirects=True)
        assert response.status_code == 200
        # After logout, should redirect to home page
        # Flash message might not be displayed on home page template
        # Just verify we're logged out by checking protected route redirects
        response = logged_in_user.get('/setup')
        assert response.status_code == 302
        assert '/auth/login' in response.location


class TestAuthorization:
    """Test authorization and protected routes."""
    
    def test_setup_requires_login(self, client):
        """Test setup page requires login."""
        response = client.get('/setup')
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_dashboard_requires_login(self, client):
        """Test dashboard requires login."""
        response = client.get('/dashboard')
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_history_requires_login(self, client):
        """Test history requires login."""
        response = client.get('/history')
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_interview_requires_login(self, client):
        """Test interview page requires login."""
        response = client.get('/interview?role=python-developer&type=technical&difficulty=easy&questions=3')
        assert response.status_code == 302
        assert '/auth/login' in response.location
    
    def test_user_isolation(self, client):
        """Test users cannot access each other's interviews."""
        # Create user1 and complete an interview
        register_user(client, 'user1', 'user1@example.com', 'password123')
        # Verify logged in
        response = client.get('/setup')
        if response.status_code == 302:
            login_user(client, 'user1', 'password123')
        
        # Complete an interview
        response = client.get('/interview?role=python-developer&type=technical&difficulty=easy&questions=2')
        assert response.status_code == 200
        
        # Get CSRF token
        response = client.get('/interview/question')
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        # Answer questions
        for i in range(2):
            response = client.post('/submit_answer', data={
                'answer': f'Test answer {i+1} with enough words to pass validation.',
                'csrf_token': get_csrf_token(client, '/interview/question')
            }, follow_redirects=True)
            if i < 1:  # Not the last question
                pass  # CSRF token will be fetched fresh on next iteration
        
        # Get the interview ID
        response = client.get('/history')
        interview_id_match = re.search(r'/history/(\d+)', response.get_data(as_text=True))
        interview_id = interview_id_match.group(1) if interview_id_match else None
        
        assert interview_id is not None
        
        # Logout user1
        client.get('/auth/logout')
        
        # Create user2
        register_user(client, 'user2', 'user2@example.com', 'password123')
        
        # Try to access user1's interview
        response = client.get(f'/history/{interview_id}', follow_redirects=False)
        assert response.status_code == 404


class TestAuthorization:
    def test_profile_page(self, logged_in_user):
        """Test profile page is accessible when logged in."""
        response = logged_in_user.get('/auth/profile')
        assert response.status_code == 200
        assert b'Your Profile' in response.data


class TestInterviewFlow:
    """Test interview workflow."""
    
    def test_interview_setup_and_completion(self, logged_in_user):
        """Test complete interview flow."""
        # Start interview
        response = logged_in_user.get('/interview?role=python-developer&type=technical&difficulty=easy&questions=2')
        assert response.status_code == 200
        
        # Get first question
        response = logged_in_user.get('/interview/question')
        assert response.status_code == 200
        import re
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        # Answer first question
        response = logged_in_user.post('/submit_answer', data={
            'answer': 'Python is a high-level programming language known for its readability and simplicity.',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        assert response.status_code == 200
        
        # Get second question
        response = logged_in_user.get('/interview/question')
        assert response.status_code == 200
        csrf_match = re.search(r'name="csrf_token" value="([^"]*)"', response.get_data(as_text=True))
        csrf_token = csrf_match.group(1) if csrf_match else ''
        
        # Answer second question
        response = logged_in_user.post('/submit_answer', data={
            'answer': 'A list is mutable while a tuple is immutable. Lists can be modified after creation.',
            'csrf_token': csrf_token
        }, follow_redirects=True)
        assert response.status_code == 200
        assert response.request.path == '/completed'
        
        # Verify completed page
        response = logged_in_user.get('/completed')
        assert response.status_code == 200
        assert b'Interview Completed' in response.data


class TestErrorPages:
    """Test error pages."""
    
    def test_404_page(self, client):
        """Test 404 error page."""
        response = client.get('/nonexistent-page-xyz')
        assert response.status_code == 404
        assert b'Not Found' in response.data or b'404' in response.data
    
    def test_401_page(self, client):
        """Test 401 error page (via protected route)."""
        response = client.get('/setup', follow_redirects=False)
        assert response.status_code == 302
        # The login page should be shown
        response = client.get(response.location)
        assert response.status_code == 200


class TestCSRFProtection:
    """Test CSRF protection."""
    
    def test_csrf_token_in_forms(self, client):
        """Test CSRF tokens are present in forms."""
        response = client.get('/auth/login')
        assert b'csrf_token' in response.data
        
        response = client.get('/auth/register')
        assert b'csrf_token' in response.data
    
    def test_csrf_rejection(self, client):
        """Test CSRF token validation rejects invalid tokens."""
        response = client.post('/auth/login', data={
            'username': 'test',
            'password': 'test',
            'csrf_token': 'invalid-token'
        }, follow_redirects=True)
        # Should reject with 400
        assert response.status_code == 400 or b'CSRF' in response.data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])