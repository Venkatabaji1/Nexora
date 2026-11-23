"""
User and Admin Management Business Logic for Nexora.
Handles user profile updates, seller moderation (approval/rejection/suspension), and user analytics.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple, Optional
from bson import ObjectId
from app.config.db import get_users_collection
from app.models.user import serialize_user, UserRoles, SellerStatus


class UserService:

    @staticmethod
    def get_profile(user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve user profile by ID."""
        try:
            users_coll = get_users_collection()
            user_doc = users_coll.find_one({"_id": ObjectId(user_id)})
            return serialize_user(user_doc)
        except Exception:
            return None

    @staticmethod
    def update_profile(user_id: str, data: Dict[str, Any]) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Update user profile fields (name, phone, address, business details)."""
        try:
            users_coll = get_users_collection()
            user_doc = users_coll.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return False, "User not found.", None

            update_fields: Dict[str, Any] = {
                "updated_at": datetime.now(timezone.utc)
            }

            if "name" in data and data["name"].strip():
                update_fields["name"] = data["name"].strip()
            if "phone" in data:
                update_fields["phone"] = data["phone"].strip()
            if "address" in data:
                update_fields["address"] = data["address"]

            # If seller, allow updating business description or contact phone
            if user_doc.get("role") == UserRoles.SELLER and "seller_profile" in data:
                sp = data["seller_profile"]
                for key in ["business_name", "business_description", "contact_phone"]:
                    if key in sp:
                        update_fields[f"seller_profile.{key}"] = sp[key]

            users_coll.update_one({"_id": ObjectId(user_id)}, {"$set": update_fields})
            updated_doc = users_coll.find_one({"_id": ObjectId(user_id)})
            return True, "Profile updated successfully.", serialize_user(updated_doc)

        except Exception as e:
            return False, f"Failed to update profile: {str(e)}", None

    # -------------------------------------------------------------
    # Admin Moderation Operations
    # -------------------------------------------------------------
    @staticmethod
    def get_sellers(status_filter: Optional[str] = None, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Admin: Retrieve sellers list filtered by approval status."""
        users_coll = get_users_collection()
        query: Dict[str, Any] = {"role": UserRoles.SELLER}

        if status_filter:
            query["seller_profile.status"] = status_filter

        skip = max(0, (page - 1) * limit)
        total = users_coll.count_documents(query)
        cursor = users_coll.find(query).sort("created_at", -1).skip(skip).limit(limit)

        sellers = [serialize_user(doc) for doc in cursor]
        return {
            "sellers": sellers,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
        }

    @staticmethod
    def update_seller_status(seller_id: str, status: str, admin_notes: str = "") -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Admin: Approve, reject, or suspend a seller account."""
        valid_statuses = [SellerStatus.APPROVED, SellerStatus.REJECTED, SellerStatus.SUSPENDED, SellerStatus.PENDING]
        if status not in valid_statuses:
            return False, f"Invalid status. Must be one of: {valid_statuses}", None

        try:
            users_coll = get_users_collection()
            seller = users_coll.find_one({"_id": ObjectId(seller_id), "role": UserRoles.SELLER})

            if not seller:
                return False, "Seller not found.", None

            is_approved = (status == SellerStatus.APPROVED)
            now = datetime.now(timezone.utc)

            update_data = {
                "is_approved": is_approved,
                "seller_profile.status": status,
                "seller_profile.moderated_at": now.isoformat(),
                "seller_profile.admin_notes": admin_notes,
                "updated_at": now,
            }

            users_coll.update_one({"_id": ObjectId(seller_id)}, {"$set": update_data})
            updated_doc = users_coll.find_one({"_id": ObjectId(seller_id)})
            return True, f"Seller status updated to '{status}'.", serialize_user(updated_doc)

        except Exception as e:
            return False, f"Failed to update seller status: {str(e)}", None

    @staticmethod
    def get_customers(page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Admin: List registered customer accounts."""
        users_coll = get_users_collection()
        query = {"role": UserRoles.CUSTOMER}

        skip = max(0, (page - 1) * limit)
        total = users_coll.count_documents(query)
        cursor = users_coll.find(query).sort("created_at", -1).skip(skip).limit(limit)

        customers = [serialize_user(doc) for doc in cursor]
        return {
            "customers": customers,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
        }

    @staticmethod
    def get_user_stats() -> Dict[str, Any]:
        """Admin: Compute real-time user metrics dynamically from MongoDB."""
        users_coll = get_users_collection()

        total_customers = users_coll.count_documents({"role": UserRoles.CUSTOMER})
        total_sellers = users_coll.count_documents({"role": UserRoles.SELLER})
        pending_sellers = users_coll.count_documents({"role": UserRoles.SELLER, "seller_profile.status": SellerStatus.PENDING})
        approved_sellers = users_coll.count_documents({"role": UserRoles.SELLER, "is_approved": True})
        suspended_sellers = users_coll.count_documents({"role": UserRoles.SELLER, "seller_profile.status": SellerStatus.SUSPENDED})

        return {
            "total_customers": total_customers,
            "total_sellers": total_sellers,
            "pending_sellers": pending_sellers,
            "approved_sellers": approved_sellers,
            "suspended_sellers": suspended_sellers,
        }
