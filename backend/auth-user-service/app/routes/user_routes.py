"""
User and Admin Moderation API Route Definitions.
Mounted under /api/users.
"""

from flask import Blueprint
from app.controllers.user_controller import UserController
from app.middlewares.auth_middleware import token_required, roles_required
from app.models.user import UserRoles

user_bp = Blueprint("users", __name__)

# User Profile Routes (Authenticated Users)
user_bp.route("/profile", methods=["GET"])(token_required(UserController.get_profile))
user_bp.route("/profile", methods=["PUT"])(token_required(UserController.update_profile))

# Admin Moderation Routes
user_bp.route("/sellers", methods=["GET"])(
    token_required(roles_required(UserRoles.ADMIN)(UserController.get_sellers))
)
user_bp.route("/sellers/<seller_id>/status", methods=["PUT"])(
    token_required(roles_required(UserRoles.ADMIN)(UserController.update_seller_status))
)
user_bp.route("/customers", methods=["GET"])(
    token_required(roles_required(UserRoles.ADMIN)(UserController.get_customers))
)
user_bp.route("/stats", methods=["GET"])(
    token_required(roles_required(UserRoles.ADMIN)(UserController.get_user_stats))
)
