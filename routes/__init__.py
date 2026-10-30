from flask import Blueprint

from routes.dashboard import dashboard_bp
from routes.auth import auth_bp


def register_blueprints(app):
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(auth_bp)