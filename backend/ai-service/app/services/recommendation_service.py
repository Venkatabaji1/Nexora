"""
Dynamic Recommendation Engine for Nexora Electronics Marketplace.
Implements content-based filtering, category/brand affinity, price proximity, and user order history personalization.
"""

from typing import List, Dict, Any, Optional
from bson import ObjectId
from app.config.db import (
    get_products_collection,
    get_orders_collection,
    get_reviews_collection,
)
from app.models.ai_schema import ProductSummary


def serialize_summary(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Formats raw MongoDB product doc into structured ProductSummary."""
    price = float(doc.get("price", 0.0))
    discount = float(doc.get("discount_percent", 0.0))
    final_price = round(price * (1.0 - (discount / 100.0)), 2)

    images = doc.get("images", [])
    primary_image = images[0] if (images and len(images) > 0) else None

    # Format key specs into concise readable tags
    raw_specs = doc.get("specifications", {})
    key_specs = []
    if isinstance(raw_specs, dict):
        for k, v in list(raw_specs.items())[:3]:
            key_specs.append(f"{k.capitalize()}: {v}")

    stock = int(doc.get("stock", 0))

    return {
        "id": str(doc.get("_id", "")),
        "title": doc.get("title", ""),
        "brand": doc.get("brand", ""),
        "category_id": doc.get("category_id", ""),
        "price": price,
        "discount_percent": discount,
        "final_price": final_price,
        "average_rating": float(doc.get("average_rating", 0.0)),
        "review_count": int(doc.get("review_count", 0)),
        "in_stock": stock > 0,
        "image": primary_image,
        "key_specs": key_specs,
    }


class RecommendationService:

    @classmethod
    def get_content_recommendations(
        cls, product_id: str, limit: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Content-Based Similarity:
        Scores candidate products based on category affinity, brand match, price proximity, and ratings.
        """
        products_coll = get_products_collection()
        try:
            target = products_coll.find_one({"_id": ObjectId(product_id)})
        except Exception:
            return []

        if not target:
            return []

        target_cat = target.get("category_id")
        target_brand = target.get("brand", "").lower()
        target_price = float(target.get("price", 1.0))

        # Query active candidates excluding target product
        candidates = list(
            products_coll.find({
                "_id": {"$ne": ObjectId(product_id)},
                "is_active": True,
            }).limit(50)
        )

        scored_candidates = []
        for cand in candidates:
            score = 0.0

            # 1. Category Similarity (Weight: 0.35)
            if cand.get("category_id") == target_cat:
                score += 0.35

            # 2. Brand Similarity (Weight: 0.20)
            if cand.get("brand", "").lower() == target_brand:
                score += 0.20

            # 3. Price Proximity (Weight: 0.25)
            cand_price = float(cand.get("price", 1.0))
            max_p = max(target_price, cand_price, 1.0)
            price_diff = abs(target_price - cand_price)
            proximity = max(0.0, 1.0 - (price_diff / max_p))
            score += proximity * 0.25

            # 4. Rating & Quality (Weight: 0.20)
            cand_rating = float(cand.get("average_rating", 0.0))
            score += (cand_rating / 5.0) * 0.20

            scored_candidates.append((score, cand))

        # Sort descending by composite score
        scored_candidates.sort(key=lambda x: x[0], reverse=True)
        top_candidates = [serialize_summary(c[1]) for c in scored_candidates[:limit]]
        return top_candidates

    @classmethod
    def get_user_recommendations(
        cls, user_id: str, limit: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Personalized Recommendations:
        Evaluates user's past purchased electronics to prioritize complementary categories.
        """
        orders_coll = get_orders_collection()
        products_coll = get_products_collection()

        try:
            # Inspect user's order history
            user_orders = list(orders_coll.find({"user_id": user_id}).sort("created_at", -1).limit(10))
            purchased_categories = []
            purchased_ids = set()

            for order in user_orders:
                for item in order.get("items", []):
                    purchased_ids.add(item.get("product_id"))
                    p_doc = products_coll.find_one({"_id": ObjectId(item["product_id"])})
                    if p_doc and p_doc.get("category_id"):
                        purchased_categories.append(p_doc["category_id"])

            if purchased_categories:
                # Most frequent category
                fav_cat = max(set(purchased_categories), key=purchased_categories.count)
                query = {
                    "category_id": fav_cat,
                    "is_active": True,
                }
                candidates = list(
                    products_coll.find(query)
                    .sort("average_rating", -1)
                    .limit(limit * 2)
                )
                filtered = [
                    serialize_summary(p) for p in candidates
                    if str(p["_id"]) not in purchased_ids
                ][:limit]

                if filtered:
                    return filtered

        except Exception:
            pass

        # Fallback to trending electronics
        return cls.get_trending_products(limit=limit)

    @classmethod
    def get_trending_products(cls, limit: int = 6) -> List[Dict[str, Any]]:
        """Returns top-rated available electronics products across Nexora."""
        products_coll = get_products_collection()
        cursor = (
            products_coll.find({"is_active": True, "stock": {"$gt": 0}})
            .sort([("average_rating", -1), ("review_count", -1)])
            .limit(limit)
        )
        return [serialize_summary(doc) for doc in cursor]
