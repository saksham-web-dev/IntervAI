from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

from models.database import (
    create_user,
    get_user_by_username,
    get_user_by_email,
    get_user_by_id,
    update_user_profile,
    verify_password
)

auth_bp = Blueprint("auth_bp", __name__, url_prefix="/auth")


# ==========================================================
# REGISTER
# ==========================================================

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")
    target_role = request.form.get("target_role", "").strip() or None

    # Validation
    if not username:
        flash("Username is required.", "error")
        return render_template("register.html"), 400

    if not email:
        flash("Email is required.", "error")
        return render_template("register.html"), 400

    if not password:
        flash("Password is required.", "error")
        return render_template("register.html"), 400

    if password != confirm_password:
        flash("Passwords do not match.", "error")
        return render_template("register.html"), 400

    if len(password) < 8:
        flash("Password must be at least 8 characters.", "error")
        return render_template("register.html"), 400

    # Check if username or email already exists
    if get_user_by_username(username):
        flash("Username already taken.", "error")
        return render_template("register.html"), 400

    if get_user_by_email(email):
        flash("Email already registered.", "error")
        return render_template("register.html"), 400

    # Create user
    try:
        user_id = create_user(username, email, password, target_role)
        session["user_id"] = user_id
        session["username"] = username
        flash("Registration successful! Welcome to IntervAI.", "success")
        return redirect(url_for("interview_setup"))
    except ValueError as e:
        flash(str(e), "error")
        return render_template("register.html"), 400
    except Exception:
        flash("An error occurred during registration. Please try again.", "error")
        return render_template("register.html"), 500


# ==========================================================
# LOGIN
# ==========================================================

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        # Redirect if already logged in
        if "user_id" in session:
            return redirect(url_for("interview_setup"))
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    remember = request.form.get("remember") == "on"

    if not username or not password:
        flash("Please enter both username and password.", "error")
        return render_template("login.html"), 400

    user = get_user_by_username(username)

    if not user or not verify_password(user, password):
        flash("Invalid username or password.", "error")
        return render_template("login.html"), 401

    # Set session
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    session.permanent = remember

    flash(f"Welcome back, {username}!", "success")

    # Redirect to next page or interview setup
    next_page = request.args.get("next")
    if next_page and next_page.startswith("/"):
        return redirect(next_page)
    return redirect(url_for("interview_setup"))


# ==========================================================
# LOGOUT
# ==========================================================

@auth_bp.route("/logout")
def logout():
    username = session.get("username", "User")
    session.clear()
    flash(f"Goodbye, {username}! You have been logged out.", "info")
    return redirect(url_for("home"))


# ==========================================================
# PROFILE
# ==========================================================

@auth_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        flash("Please log in to access your profile.", "error")
        return redirect(url_for("auth_bp.login", next="/auth/profile"))

    user = get_user_by_id(session["user_id"])

    if request.method == "POST":
        target_role = request.form.get("target_role", "").strip() or None
        user = update_user_profile(session["user_id"], target_role)
        flash("Profile updated successfully.", "success")
        return redirect(url_for("auth_bp.profile"))

    return render_template("profile.html", user=user)