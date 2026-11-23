"""
Product Business Logic for Nexora Product Service.
Handles dynamic product catalog in MongoDB, full-text search, inventory reservation, and reviews.
"""

import re
import hashlib
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Tuple
from bson import ObjectId
from pymongo import ReturnDocument, ASCENDING, DESCENDING
from app.config.db import get_products_collection, get_reviews_collection
from app.config.redis_client import ProductCacheManager, settings
from app.models.product_schema import ProductCreate, ProductUpdate, ReviewCreate


def generate_slug(title: str) -> str:
    clean = re.sub(r"[^\w\s-]", "", title).strip().lower()
    slug = re.sub(r"[-\s]+", "-", clean)
    unique_suffix = hashlib.md5(title.encode()).hexdigest()[:6]
    return f"{slug}-{unique_suffix}"


def serialize_product(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not doc:
        return None
    p = dict(doc)
    p["id"] = str(p.pop("_id"))

    price = float(p.get("price", 0.0))
    discount = float(p.get("discount_percent", 0.0))
    p["final_price"] = round(price * (1.0 - (discount / 100.0)), 2)

    stock = int(p.get("stock", 0))
    p["in_stock"] = stock > 0
    p["stock"] = stock

    if "created_at" in p and isinstance(p["created_at"], datetime):
        p["created_at"] = p["created_at"].isoformat()
    if "updated_at" in p and isinstance(p["updated_at"], datetime):
        p["updated_at"] = p["updated_at"].isoformat()

    return p


class ProductService:

    @staticmethod
    def get_products(
        search: Optional[str] = None,
        category_id: Optional[str] = None,
        brand: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_rating: Optional[float] = None,
        in_stock_only: bool = False,
        sort_by: str = "newest",
        page: int = 1,
        limit: int = 12,
    ) -> Dict[str, Any]:
        """Dynamically query MongoDB with rich filtering, search, and sorting."""
        # Check Redis Cache
        cache_params = f"{search}_{category_id}_{brand}_{min_price}_{max_price}_{min_rating}_{in_stock_only}_{sort_by}_{page}_{limit}"
        cache_key = f"cache:products:list:{hashlib.md5(cache_params.encode()).hexdigest()}"
        cached = ProductCacheManager.get(cache_key)
        if cached:
            return cached

        products_coll = get_products_collection()
        query: Dict[str, Any] = {"is_active": True}

        # Search filter (Regex match across title, brand, description for flexible matching)
        if search and search.strip():
            regex = re.compile(re.escape(search.strip()), re.IGNORECASE)
            query["$or"] = [
                {"title": {"$regex": regex}},
                {"brand": {"$regex": regex}},
                {"description": {"$regex": regex}},
            ]

        if category_id and category_id.strip():
            query["category_id"] = category_id.strip()

        if brand and brand.strip():
            query["brand"] = {"$regex": re.compile(f"^{re.escape(brand.strip())}$", re.IGNORECASE)}

        # Price range filter
        if min_price is not None or max_price is not None:
            price_query: Dict[str, Any] = {}
            if min_price is not None:
                price_query["$gte"] = float(min_price)
            if max_price is not None:
                price_query["$lte"] = float(max_price)
            query["price"] = price_query

        if min_rating is not None and min_rating > 0:
            query["average_rating"] = {"$gte": float(min_rating)}

        if in_stock_only:
            query["stock"] = {"$gt": 0}

        # Sorting logic
        sort_field = "created_at"
        sort_dir = DESCENDING
        if sort_by == "price_asc":
            sort_field = "price"
            sort_dir = ASCENDING
        elif sort_by == "price_desc":
            sort_field = "price"
            sort_dir = DESCENDING
        elif sort_by == "rating":
            sort_field = "average_rating"
            sort_dir = DESCENDING

        total = products_coll.count_documents(query)
        skip = max(0, (page - 1) * limit)
        cursor = products_coll.find(query).sort(sort_field, sort_dir).skip(skip).limit(limit)

        products = [serialize_product(p) for p in cursor]
        result = {
            "products": products,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
        }

        # Cache in Redis for fast repeated searches
        ProductCacheManager.set(cache_key, result, ttl_seconds=settings.CACHE_TTL_PRODUCTS)
        return result

    @staticmethod
    def get_product_by_id(product_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve single product with Redis read-through caching."""
        cache_key = f"cache:product:{product_id}"
        cached = ProductCacheManager.get(cache_key)
        if cached:
            return cached

        try:
            products_coll = get_products_collection()
            doc = products_coll.find_one({"_id": ObjectId(product_id)})
            serialized = serialize_product(doc)
            if serialized:
                ProductCacheManager.set(cache_key, serialized, ttl_seconds=settings.CACHE_TTL_PRODUCTS)
            return serialized
        except Exception:
            return None

    @staticmethod
    def create_product(seller_id: str, seller_name: str, data: ProductCreate) -> Dict[str, Any]:
        """Seller or Admin creates an electronic product in MongoDB."""
        products_coll = get_products_collection()
        now = datetime.now(timezone.utc)
        slug = generate_slug(data.title)

        doc = {
            "title": data.title.strip(),
            "slug": slug,
            "description": data.description.strip(),
            "brand": data.brand.strip(),
            "category_id": data.category_id.strip(),
            "price": float(data.price),
            "discount_percent": float(data.discount_percent),
            "stock": int(data.stock),
            "images": data.images,
            "specifications": data.specifications,
            "seller_id": seller_id,
            "seller_name": seller_name,
            "average_rating": 0.0,
            "review_count": 0,
            "is_active": data.is_active,
            "created_at": now,
            "updated_at": now,
        }

        res = products_coll.insert_one(doc)
        doc["_id"] = res.inserted_id

        # Invalidate listing caches
        ProductCacheManager.invalidate_product(str(res.inserted_id))
        return serialize_product(doc)

    @staticmethod
    def update_product(
        product_id: str,
        user_id: str,
        user_role: str,
        data: ProductUpdate
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Updates product with strict seller ownership verification."""
        try:
            products_coll = get_products_collection()
            existing = products_coll.find_one({"_id": ObjectId(product_id)})

            if not existing:
                return False, "Product not found.", None

            # Enforce ownership: sellers can only edit their own products
            if user_role == "seller" and existing.get("seller_id") != user_id:
                return False, "Permission denied. You can only modify your own products.", None

            update_data: Dict[str, Any] = {
                "updated_at": datetime.now(timezone.utc)
            }

            for field, val in data.model_dump(exclude_unset=True).items():
                if val is not None:
                    update_data[field] = val

            if "title" in update_data and update_data["title"] != existing.get("title"):
                update_data["slug"] = generate_slug(update_data["title"])

            products_coll.update_one({"_id": ObjectId(product_id)}, {"$set": update_data})
            updated_doc = products_coll.find_one({"_id": ObjectId(product_id)})

            # Invalidate Redis cache
            ProductCacheManager.invalidate_product(product_id)
            return True, "Product updated successfully.", serialize_product(updated_doc)

        except Exception as e:
            return False, f"Failed to update product: {str(e)}", None

    @staticmethod
    def delete_product(product_id: str, user_id: str, user_role: str) -> Tuple[bool, str]:
        """Deletes product with strict seller ownership check."""
        try:
            products_coll = get_products_collection()
            existing = products_coll.find_one({"_id": ObjectId(product_id)})

            if not existing:
                return False, "Product not found."

            if user_role == "seller" and existing.get("seller_id") != user_id:
                return False, "Permission denied. You can only delete your own products."

            products_coll.delete_one({"_id": ObjectId(product_id)})
            get_reviews_collection().delete_many({"product_id": product_id})

            # Invalidate Redis cache
            ProductCacheManager.invalidate_product(product_id)
            return True, "Product deleted successfully."

        except Exception as e:
            return False, f"Failed to delete product: {str(e)}"

    @staticmethod
    def get_seller_products(seller_id: str, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Retrieve products for a specific seller dashboard."""
        products_coll = get_products_collection()
        query = {"seller_id": seller_id}

        total = products_coll.count_documents(query)
        skip = max(0, (page - 1) * limit)
        cursor = products_coll.find(query).sort("created_at", -1).skip(skip).limit(limit)

        products = [serialize_product(p) for p in cursor]
        return {
            "products": products,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
        }

    @staticmethod
    def get_seller_stats(seller_id: str) -> Dict[str, Any]:
        """Aggregate seller inventory and listing metrics dynamically."""
        products_coll = get_products_collection()
        query = {"seller_id": seller_id}
        total_products = products_coll.count_documents(query)
        pipeline = [
            {"$match": query},
            {"$group": {"_id": None, "total_stock": {"$sum": "$stock"}}}
        ]
        stock_res = list(products_coll.aggregate(pipeline))
        total_stock = stock_res[0]["total_stock"] if stock_res else 0
        low_stock = products_coll.count_documents({"seller_id": seller_id, "stock": {"$lte": 5, "$gt": 0}})
        out_of_stock = products_coll.count_documents({"seller_id": seller_id, "stock": 0})
        return {
            "total_products": total_products,
            "total_stock": total_stock,
            "low_stock": low_stock,
            "out_of_stock": out_of_stock,
        }

    @staticmethod
    def get_catalog_stats() -> Dict[str, Any]:
        """Aggregate platform-wide catalog metrics dynamically for admin."""
        products_coll = get_products_collection()
        total_products = products_coll.count_documents({})
        active_products = products_coll.count_documents({"is_active": True})
        out_of_stock = products_coll.count_documents({"stock": 0})
        pipeline = [
            {"$group": {"_id": None, "total_stock": {"$sum": "$stock"}}}
        ]
        res = list(products_coll.aggregate(pipeline))
        total_stock = res[0]["total_stock"] if res else 0
        return {
            "total_products": total_products,
            "active_products": active_products,
            "out_of_stock": out_of_stock,
            "total_inventory_units": total_stock,
        }

    # -------------------------------------------------------------
    # Atomic Inventory Operations (Used by Order Service)
    # -------------------------------------------------------------
    @staticmethod
    def reserve_stock(product_id: str, quantity: int) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Atomically checks and decrements stock to prevent overselling."""
        try:
            products_coll = get_products_collection()
            # Atomic condition: stock must be >= quantity
            updated_doc = products_coll.find_one_and_update(
                {"_id": ObjectId(product_id), "stock": {"$gte": quantity}},
                {"$inc": {"stock": -quantity}, "$set": {"updated_at": datetime.now(timezone.utc)}},
                return_document=ReturnDocument.AFTER,
            )

            if not updated_doc:
                return False, "Insufficient stock or product unavailable.", None

            ProductCacheManager.invalidate_product(product_id)
            return True, "Stock reserved successfully.", serialize_product(updated_doc)

        except Exception as e:
            return False, f"Stock reservation error: {str(e)}", None

    @staticmethod
    def release_stock(product_id: str, quantity: int) -> bool:
        """Restores stock when an order is cancelled."""
        try:
            products_coll = get_products_collection()
            products_coll.update_one(
                {"_id": ObjectId(product_id)},
                {"$inc": {"stock": quantity}, "$set": {"updated_at": datetime.now(timezone.utc)}},
            )
            ProductCacheManager.invalidate_product(product_id)
            return True
        except Exception:
            return False

    # -------------------------------------------------------------
    # Reviews and Dynamic Ratings
    # -------------------------------------------------------------
    @staticmethod
    def add_review(product_id: str, user_id: str, user_name: str, data: ReviewCreate) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Submits a customer review and dynamically updates product rating."""
        try:
            products_coll = get_products_collection()
            if not products_coll.find_one({"_id": ObjectId(product_id)}):
                return False, "Product not found.", None

            reviews_coll = get_reviews_collection()
            # Enforce 1 review per product per customer
            if reviews_coll.find_one({"product_id": product_id, "user_id": user_id}):
                return False, "You have already submitted a review for this product.", None

            now = datetime.now(timezone.utc)
            rev_doc = {
                "product_id": product_id,
                "user_id": user_id,
                "user_name": user_name,
                "rating": int(data.rating),
                "comment": data.comment.strip(),
                "created_at": now,
            }

            res = reviews_coll.insert_one(rev_doc)
            rev_doc["_id"] = res.inserted_id

            # Dynamic aggregation to recalculate product rating
            pipeline = [
                {"$match": {"product_id": product_id}},
                {"$group": {"_id": None, "avg": {"$avg": "$rating"}, "count": {"$sum": 1}}},
            ]
            agg = list(reviews_coll.aggregate(pipeline))
            if agg:
                avg_rating = round(float(agg[0]["avg"]), 1)
                count = int(agg[0]["count"])
            else:
                avg_rating = 0.0
                count = 0

            products_coll.update_one(
                {"_id": ObjectId(product_id)},
                {"$set": {"average_rating": avg_rating, "review_count": count}},
            )

            ProductCacheManager.invalidate_product(product_id)
            rev_doc["id"] = str(rev_doc.pop("_id"))
            rev_doc["created_at"] = now.isoformat()
            return True, "Review submitted successfully.", rev_doc

        except Exception as e:
            return False, f"Failed to submit review: {str(e)}", None

    @staticmethod
    def get_product_reviews(product_id: str) -> List[Dict[str, Any]]:
        """Retrieve reviews for a product."""
        reviews_coll = get_reviews_collection()
        cursor = reviews_coll.find({"product_id": product_id}).sort("created_at", -1)
        reviews = []
        for r in cursor:
            rev = dict(r)
            rev["id"] = str(rev.pop("_id"))
            if "created_at" in rev and isinstance(rev["created_at"], datetime):
                rev["created_at"] = rev["created_at"].isoformat()
            reviews.append(rev)
        return reviews
