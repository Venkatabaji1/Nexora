"""
Core Authentication Business Logic for Nexora.
Handles user registration, bcrypt password hashing, JWT generation, and session management.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Tuple
import bcrypt
import jwt
from bson import ObjectId
from app.config.settings import settings
from app.config.db import get_users_collection
from app.config.redis_client import RedisSessionManager
from app.models.user import serialize_user, UserRoles, SellerStatus


class AuthService:

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plaintext password using bcrypt with salt rounds = 12."""
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify plain password against stored bcrypt hash."""
        try:
            return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
        except Exception:
            return False

    @classmethod
    def generate_tokens(cls, user_doc: Dict[str, Any]) -> Tuple[str, str, str]:
        """Generates access token (short-lived) and refresh token (long-lived).
        Returns: (access_token, refresh_token, jti)
        """
        now = datetime.now(timezone.utc)
        user_id = str(user_doc["_id"])
        jti = str(uuid.uuid4())

        # Access Token Payload
        access_payload = {
            "sub": user_id,
            "email": user_doc["email"],
            "role": user_doc.get("role", UserRoles.CUSTOMER),
            "name": user_doc.get("name", ""),
            "jti": jti,
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        }

        # Refresh Token Payload
        refresh_jti = str(uuid.uuid4())
        refresh_payload = {
            "sub": user_id,
            "jti": refresh_jti,
            "type": "refresh",
            "iat": now,
            "exp": now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        }

        access_token = jwt.encode(access_payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        refresh_token = jwt.encode(refresh_payload, settings.JWT_REFRESH_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

        # Store session in Redis if available (non-blocking)
        try:
            session_data = {
                "user_id": user_id,
                "email": user_doc["email"],
                "role": user_doc.get("role"),
                "access_jti": jti,
                "login_time": now.isoformat(),
            }
            ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
            RedisSessionManager.set_session(user_id, session_data, ttl_seconds=ttl)
        except Exception:
            pass

        return access_token, refresh_token, jti

    @classmethod
    def register_customer(cls, data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """Dynamically registers a new customer in MongoDB."""
        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        confirm_password = data.get("confirm_password", "")

        # Validations
        if not name or not email or not password:
            return False, "Name, email, and password are required.", {}
        if password != confirm_password:
            return False, "Passwords do not match.", {}
        if len(password) < 6:
            return False, "Password must be at least 6 characters.", {}

        users_coll = get_users_collection()
        if users_coll.find_one({"email": email}):
            return False, "An account with this email already exists.", {}

        # Hash password and insert into MongoDB
        now = datetime.now(timezone.utc)
        user_doc = {
            "name": name,
            "email": email,
            "password_hash": cls.hash_password(password),
            "role": UserRoles.CUSTOMER,
            "is_approved": True,  # Customers are immediately active
            "phone": data.get("phone", ""),
            "created_at": now,
            "updated_at": now,
        }

        result = users_coll.insert_one(user_doc)
        user_doc["_id"] = result.inserted_id

        access_token, refresh_token, _ = cls.generate_tokens(user_doc)
        return True, "Customer registration successful.", {
            "user": serialize_user(user_doc),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }

    @classmethod
    def register_seller(cls, data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """Dynamically registers a seller in pending approval status."""
        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        confirm_password = data.get("confirm_password", "")
        business_name = data.get("business_name", "").strip()
        business_description = data.get("business_description", "").strip()
        contact_phone = data.get("contact_phone", "").strip()

        # Validations
        if not name or not email or not password or not business_name:
            return False, "Name, email, password, and business name are required.", {}
        if password != confirm_password:
            return False, "Passwords do not match.", {}
        if len(password) < 6:
            return False, "Password must be at least 6 characters.", {}

        users_coll = get_users_collection()
        if users_coll.find_one({"email": email}):
            return False, "An account with this email already exists.", {}

        now = datetime.now(timezone.utc)
        seller_doc = {
            "name": name,
            "email": email,
            "password_hash": cls.hash_password(password),
            "role": UserRoles.SELLER,
            "is_approved": False,  # Pending approval by Admin
            "seller_profile": {
                "business_name": business_name,
                "business_description": business_description,
                "contact_phone": contact_phone,
                "status": SellerStatus.PENDING,
                "submitted_at": now.isoformat(),
            },
            "created_at": now,
            "updated_at": now,
        }

        result = users_coll.insert_one(seller_doc)
        seller_doc["_id"] = result.inserted_id

        return True, "Seller registration submitted successfully. Your account is pending admin approval.", {
            "user": serialize_user(seller_doc)
        }

    @classmethod
    def login(cls, data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        """Authenticates user against MongoDB bcrypt hash and generates tokens."""
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not email or not password:
            return False, "Email and password are required.", {}

        users_coll = get_users_collection()
        user_doc = users_coll.find_one({"email": email})

        if not user_doc:
            return False, "Invalid email or password.", {}

        if not cls.verify_password(password, user_doc.get("password_hash", "")):
            return False, "Invalid email or password.", {}

        # Check Seller approval status
        is_seller = user_doc.get("role") == UserRoles.SELLER
        is_approved = user_doc.get("is_approved", False)
        if is_seller and not is_approved:
            status = user_doc.get("seller_profile", {}).get("status", SellerStatus.PENDING)
            return False, f"Seller account is {status}. Please await admin approval or contact support.", {
                "status": status,
                "is_approved": False,
            }

        access_token, refresh_token, _ = cls.generate_tokens(user_doc)
        return True, "Login successful.", {
            "user": serialize_user(user_doc),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }

    @classmethod
    def refresh_access_token(cls, refresh_token_str: str) -> Tuple[bool, str, Dict[str, Any]]:
        """Issues a new short-lived access token using a valid refresh token."""
        if not refresh_token_str:
            return False, "Refresh token is required.", {}

        try:
            payload = jwt.decode(
                refresh_token_str,
                settings.JWT_REFRESH_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )

            if payload.get("type") != "refresh":
                return False, "Invalid token type.", {}

            user_id = payload.get("sub")
            users_coll = get_users_collection()
            user_doc = users_coll.find_one({"_id": ObjectId(user_id)})

            if not user_doc:
                return False, "User account no longer exists.", {}

            # Issue new access token
            now = datetime.now(timezone.utc)
            new_jti = str(uuid.uuid4())
            new_access_payload = {
                "sub": user_id,
                "email": user_doc["email"],
                "role": user_doc.get("role", UserRoles.CUSTOMER),
                "name": user_doc.get("name", ""),
                "jti": new_jti,
                "type": "access",
                "iat": now,
                "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            }

            new_access_token = jwt.encode(new_access_payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
            return True, "Token refreshed successfully.", {
                "access_token": new_access_token,
                "user": serialize_user(user_doc),
            }

        except jwt.ExpiredSignatureError:
            return False, "Refresh token has expired. Please log in again.", {}
        except jwt.InvalidTokenError:
            return False, "Invalid refresh token.", {}
        except Exception as e:
            return False, f"Token refresh failed: {str(e)}", {}

    @classmethod
    def logout(cls, user_id: str, jti: str, exp_timestamp: Optional[int] = None) -> bool:
        """Invalidates user session and blacklists the current JWT."""
        # Calculate remaining TTL for blacklist
        now_ts = int(datetime.now(timezone.utc).timestamp())
        ttl = max(60, (exp_timestamp - now_ts)) if exp_timestamp else (settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)

        # Blacklist current token
        if jti:
            RedisSessionManager.blacklist_token(jti, ttl_seconds=ttl)

        # Clear Redis session
        if user_id:
            RedisSessionManager.delete_session(user_id)

        return True
