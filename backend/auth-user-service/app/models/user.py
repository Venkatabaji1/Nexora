"""
User models and serialization utilities for Nexora Authentication Service.
"""

from datetime import datetime, timezone
from typing import Optional, Dict, Any
from bson import ObjectId


def serialize_user(user_doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Converts MongoDB BSON document into a clean, JSON-safe user dictionary.
    Removes sensitive credentials like password_hash.
    """
    if not user_doc:
        return None

    user = dict(user_doc)
    if "_id" in user:
        user["id"] = str(user.pop("_id"))
    
    # Strip security credentials
    user.pop("password_hash", None)

    # Format datetime fields
    if "created_at" in user and isinstance(user["created_at"], datetime):
        user["created_at"] = user["created_at"].isoformat()
    if "updated_at" in user and isinstance(user["updated_at"], datetime):
        user["updated_at"] = user["updated_at"].isoformat()

    return user


class UserRoles:
    CUSTOMER = "customer"
    SELLER = "seller"
    ADMIN = "admin"

    ALL = [CUSTOMER, SELLER, ADMIN]


class SellerStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"
