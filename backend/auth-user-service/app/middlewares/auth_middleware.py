"""
Authentication and Role-Based Authorization Middlewares for Flask.
"""

from functools import wraps
from flask import request, jsonify, g
import jwt
from bson import ObjectId
from app.config.settings import settings
from app.config.db import get_users_collection
from app.config.redis_client import RedisSessionManager
from app.models.user import serialize_user, UserRoles


def token_required(f):
    """Decorator to enforce and decode valid JWT Access Tokens."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({
                "success": False,
                "message": "Authorization token is missing or invalid. Format: 'Bearer <token>'."
            }), 401

        token = auth_header.split(" ")[1]

        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )

            # Check if token ID has been revoked (e.g. after logout)
            jti = payload.get("jti")
            if jti and RedisSessionManager.is_token_blacklisted(jti):
                return jsonify({
                    "success": False,
                    "message": "Session has been invalidated. Please log in again."
                }), 401

            # Fetch live user record from MongoDB
            user_id = payload.get("sub")
            users_coll = get_users_collection()
            user_doc = users_coll.find_one({"_id": ObjectId(user_id)})

            if not user_doc:
                return jsonify({
                    "success": False,
                    "message": "User account no longer exists."
                }), 401

            # Attach serialized user and token claims to Flask request context
            g.current_user = serialize_user(user_doc)
            g.token_payload = payload
            g.token_jti = jti

        except jwt.ExpiredSignatureError:
            return jsonify({
                "success": False,
                "message": "Token has expired. Please refresh or log in again."
            }), 401
        except jwt.InvalidTokenError as e:
            return jsonify({
                "success": False,
                "message": f"Invalid token: {str(e)}"
            }), 401
        except Exception as e:
            return jsonify({
                "success": False,
                "message": f"Authentication failure: {str(e)}"
            }), 500

        return f(*args, **kwargs)

    return decorated


def roles_required(*allowed_roles):
    """Decorator to enforce Role-Based Access Control (RBAC)."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not hasattr(g, "current_user") or not g.current_user:
                return jsonify({
                    "success": False,
                    "message": "Authentication required."
                }), 401

            user_role = g.current_user.get("role")
            if user_role not in allowed_roles:
                return jsonify({
                    "success": False,
                    "message": f"Access denied. Requires one of the following roles: {list(allowed_roles)}."
                }), 403

            # Special validation for sellers: check approval status
            if user_role == UserRoles.SELLER and not g.current_user.get("is_approved", False):
                return jsonify({
                    "success": False,
                    "message": "Your seller account is currently pending admin approval or has been suspended."
                }), 403

            return f(*args, **kwargs)

        return decorated_function

    return decorator
