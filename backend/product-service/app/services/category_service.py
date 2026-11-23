"""
Category Business Logic for Nexora Product Service.
Handles dynamic categories from MongoDB with Redis caching.
"""

import re
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from bson import ObjectId
from app.config.db import get_categories_collection
from app.config.redis_client import ProductCacheManager, settings
from app.models.category_schema import CategoryCreate, CategoryUpdate


def generate_slug(name: str) -> str:
    """Creates URL-friendly slug from category name."""
    clean = re.sub(r"[^\w\s-]", "", name).strip().lower()
    return re.sub(r"[-\s]+", "-", clean)


def serialize_category(doc: Dict[str, Any]) -> Dict[str, Any]:
    cat = dict(doc)
    cat["id"] = str(cat.pop("_id"))
    if "created_at" in cat and isinstance(cat["created_at"], datetime):
        cat["created_at"] = cat["created_at"].isoformat()
    return cat


class CategoryService:

    @staticmethod
    def get_all_categories() -> List[Dict[str, Any]]:
        """Retrieve all active categories with Redis caching."""
        cache_key = "cache:categories:all"
        cached = ProductCacheManager.get(cache_key)
        if cached:
            return cached

        categories_coll = get_categories_collection()
        cursor = categories_coll.find({}).sort("name", 1)
        categories = [serialize_category(doc) for doc in cursor]

        # Cache in Redis
        ProductCacheManager.set(cache_key, categories, ttl_seconds=settings.CACHE_TTL_CATEGORIES)
        return categories

    @staticmethod
    def get_category_by_id(cat_id: str) -> Optional[Dict[str, Any]]:
        try:
            categories_coll = get_categories_collection()
            doc = categories_coll.find_one({"_id": ObjectId(cat_id)})
            return serialize_category(doc) if doc else None
        except Exception:
            return None

    @staticmethod
    def create_category(data: CategoryCreate) -> Dict[str, Any]:
        categories_coll = get_categories_collection()
        slug = data.slug or generate_slug(data.name)

        if categories_coll.find_one({"slug": slug}):
            raise ValueError(f"Category with slug '{slug}' already exists.")

        cat_doc = {
            "name": data.name.strip(),
            "slug": slug,
            "icon": data.icon or "Cpu",
            "description": data.description.strip(),
            "created_at": datetime.now(timezone.utc),
        }

        res = categories_coll.insert_one(cat_doc)
        cat_doc["_id"] = res.inserted_id

        # Invalidate Redis category cache
        ProductCacheManager.invalidate_categories()
        return serialize_category(cat_doc)

    @staticmethod
    def update_category(cat_id: str, data: CategoryUpdate) -> Optional[Dict[str, Any]]:
        try:
            categories_coll = get_categories_collection()
            update_fields: Dict[str, Any] = {}

            if data.name:
                update_fields["name"] = data.name.strip()
                if not data.slug:
                    update_fields["slug"] = generate_slug(data.name)
            if data.slug:
                update_fields["slug"] = data.slug
            if data.icon:
                update_fields["icon"] = data.icon
            if data.description is not None:
                update_fields["description"] = data.description

            if not update_fields:
                return CategoryService.get_category_by_id(cat_id)

            update_fields["updated_at"] = datetime.now(timezone.utc)
            categories_coll.update_one({"_id": ObjectId(cat_id)}, {"$set": update_fields})

            # Invalidate Redis cache
            ProductCacheManager.invalidate_categories()
            return CategoryService.get_category_by_id(cat_id)
        except Exception:
            return None

    @staticmethod
    def delete_category(cat_id: str) -> bool:
        try:
            categories_coll = get_categories_collection()
            res = categories_coll.delete_one({"_id": ObjectId(cat_id)})
            if res.deleted_count > 0:
                ProductCacheManager.invalidate_categories()
                return True
            return False
        except Exception:
            return False
