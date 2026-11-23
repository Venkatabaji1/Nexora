"""
Authentication API Route Definitions.
Mounted under /api/auth.
"""

from flask import Blueprint
from app.controllers.auth_controller import AuthController
from app.middlewares.auth_middleware import token_required

auth_bp = Blueprint("auth", __name__)

# Public Auth Routes
auth_bp.route("/register", methods=["POST"])(AuthController.register_customer)
auth_bp.route("/register-seller", methods=["POST"])(AuthController.register_seller)
auth_bp.route("/login", methods=["POST"])(AuthController.login)
auth_bp.route("/refresh", methods=["POST"])(AuthController.refresh_token)

# Protected Auth Route
auth_bp.route("/logout", methods=["POST"])(token_required(AuthController.logout))


@auth_bp.route("/health", methods=["GET"])
def health_check():
    return {"status": "healthy", "service": "auth-user-service"}, 200
