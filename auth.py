from functools import wraps
from flask import session, flash, redirect, url_for, request

# This will be set by the app
get_user_by_id = None


def login_required(f):
    """Decorator to require authentication for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "error")
            return redirect(url_for("auth_bp.login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def get_current_user():
    """Get the current logged-in user or None."""
    if "user_id" in session and get_user_by_id:
        return get_user_by_id(session["user_id"])
    return None


def init_auth(user_loader):
    """Initialize the auth module with the user loader function."""
    global get_user_by_id
    get_user_by_id = user_loader