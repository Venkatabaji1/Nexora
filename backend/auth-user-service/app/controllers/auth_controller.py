"""
Authentication HTTP Controllers for Flask routes.
"""

from flask import request, jsonify, g
from app.services.auth_service import AuthService


class AuthController:

    @staticmethod
    def register_customer():
        data = request.get_json() or {}
        success, message, payload = AuthService.register_customer(data)
        status_code = 201 if success else 400
        return jsonify({
            "success": success,
            "message": message,
            "data": payload if success else None,
        }), status_code

    @staticmethod
    def register_seller():
        data = request.get_json() or {}
        success, message, payload = AuthService.register_seller(data)
        status_code = 201 if success else 400
        return jsonify({
            "success": success,
            "message": message,
            "data": payload if success else None,
        }), status_code

    @staticmethod
    def login():
        data = request.get_json() or {}
        success, message, payload = AuthService.login(data)
        status_code = 200 if success else 401
        return jsonify({
            "success": success,
            "message": message,
            "data": payload if success else None,
        }), status_code

    @staticmethod
    def refresh_token():
        data = request.get_json() or {}
        refresh_token_str = data.get("refresh_token")
        success, message, payload = AuthService.refresh_access_token(refresh_token_str)
        status_code = 200 if success else 401
        return jsonify({
            "success": success,
            "message": message,
            "data": payload if success else None,
        }), status_code

    @staticmethod
    def logout():
        current_user = getattr(g, "current_user", None)
        token_payload = getattr(g, "token_payload", {})
        token_jti = getattr(g, "token_jti", None)

        user_id = current_user.get("id") if current_user else None
        exp = token_payload.get("exp")

        AuthService.logout(user_id=user_id, jti=token_jti, exp_timestamp=exp)

        return jsonify({
            "success": True,
            "message": "Logged out successfully. Active session invalidated."
        }), 200
