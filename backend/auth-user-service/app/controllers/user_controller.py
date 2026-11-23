"""
User & Admin HTTP Controllers for Flask routes.
"""

from flask import request, jsonify, g
from app.services.user_service import UserService


class UserController:

    @staticmethod
    def get_profile():
        user_id = g.current_user["id"]
        profile = UserService.get_profile(user_id)
        if not profile:
            return jsonify({"success": False, "message": "Profile not found."}), 404
        return jsonify({"success": True, "data": profile}), 200

    @staticmethod
    def update_profile():
        user_id = g.current_user["id"]
        data = request.get_json() or {}
        success, message, updated_user = UserService.update_profile(user_id, data)
        status_code = 200 if success else 400
        return jsonify({
            "success": success,
            "message": message,
            "data": updated_user,
        }), status_code

    # -------------------------------------------------------------
    # Admin Moderation Actions
    # -------------------------------------------------------------
    @staticmethod
    def get_sellers():
        status = request.args.get("status")
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 20))
        result = UserService.get_sellers(status_filter=status, page=page, limit=limit)
        return jsonify({"success": True, "data": result}), 200

    @staticmethod
    def update_seller_status(seller_id: str):
        data = request.get_json() or {}
        status = data.get("status")
        admin_notes = data.get("admin_notes", "")

        if not status:
            return jsonify({"success": False, "message": "Status field is required."}), 400

        success, message, updated = UserService.update_seller_status(seller_id, status, admin_notes)
        status_code = 200 if success else 400
        return jsonify({"success": success, "message": message, "data": updated}), status_code

    @staticmethod
    def get_customers():
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 20))
        result = UserService.get_customers(page=page, limit=limit)
        return jsonify({"success": True, "data": result}), 200

    @staticmethod
    def get_user_stats():
        stats = UserService.get_user_stats()
        return jsonify({"success": True, "data": stats}), 200
