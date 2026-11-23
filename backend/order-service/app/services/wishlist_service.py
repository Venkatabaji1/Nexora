"""
Wishlist Business Logic for Nexora Order Service.
Handles customer saved items and move-to-cart operations with live product data.
"""

from datetime import datetime, timezone
from typing import Dict, Any, List
from bson import ObjectId
from app.config.db import get_wishlists_collection, get_db
from app.services.cart_service import fetch_live_product, CartService


class WishlistService:

    @classmethod
    def get_or_create_wishlist(cls, user_id: str) -> Dict[str, Any]:
        """Fetch user wishlist from MongoDB or initialize an empty wishlist."""
        wishlists_coll = get_wishlists_collection()
        wishlist_doc = wishlists_coll.find_one({"user_id": user_id})

        if not wishlist_doc:
            now = datetime.now(timezone.utc)
            new_wishlist = {
                "user_id": user_id,
                "items": [],
                "created_at": now,
                "updated_at": now,
            }
            res = wishlists_coll.insert_one(new_wishlist)
            wishlist_doc = {**new_wishlist, "_id": res.inserted_id}

        return cls.enrich_wishlist(wishlist_doc)

    @classmethod
    def enrich_wishlist(cls, wishlist_doc: Dict[str, Any]) -> Dict[str, Any]:
        """Populates live product details for each wishlist item."""
        raw_items = wishlist_doc.get("items", [])
        enriched = []

        for it in raw_items:
            product_id = it.get("product_id")
            product = fetch_live_product(product_id)
            if not product:
                continue

            price = float(product.get("price", 0.0))
            discount = float(product.get("discount_percent", 0.0))
            final_price = round(price * (1.0 - (discount / 100.0)), 2)
            stock = int(product.get("stock", 0))

            images = product.get("images", [])
            image_url = images[0] if images else None

            enriched.append({
                "product_id": str(product["_id"]),
                "title": product.get("title", ""),
                "brand": product.get("brand", ""),
                "price": price,
                "final_price": final_price,
                "discount_percent": discount,
                "image": image_url,
                "in_stock": stock > 0,
                "stock": stock,
                "added_at": it.get("added_at"),
            })

        return {
            "id": str(wishlist_doc.get("_id")),
            "user_id": wishlist_doc.get("user_id"),
            "items": enriched,
            "item_count": len(enriched),
        }

    @classmethod
    def add_item(cls, user_id: str, product_id: str) -> Dict[str, Any]:
        """Save a product to the user's wishlist."""
        product = fetch_live_product(product_id)
        if not product:
            raise ValueError("Product not found.")

        wishlists_coll = get_wishlists_collection()
        wishlist = wishlists_coll.find_one({"user_id": user_id})

        if not wishlist:
            cls.get_or_create_wishlist(user_id)
            wishlist = wishlists_coll.find_one({"user_id": user_id})

        items = wishlist.get("items", [])
        already_exists = any(it["product_id"] == product_id for it in items)

        if not already_exists:
            items.append({
                "product_id": product_id,
                "added_at": datetime.now(timezone.utc).isoformat(),
            })
            wishlists_coll.update_one(
                {"_id": wishlist["_id"]},
                {"$set": {"items": items, "updated_at": datetime.now(timezone.utc)}},
            )

        updated_doc = wishlists_coll.find_one({"_id": wishlist["_id"]})
        return cls.enrich_wishlist(updated_doc)

    @classmethod
    def remove_item(cls, user_id: str, product_id: str) -> Dict[str, Any]:
        """Remove a product from the user's wishlist."""
        wishlists_coll = get_wishlists_collection()
        wishlist = wishlists_coll.find_one({"user_id": user_id})
        if not wishlist:
            return cls.get_or_create_wishlist(user_id)

        items = [it for it in wishlist.get("items", []) if it["product_id"] != product_id]

        wishlists_coll.update_one(
            {"_id": wishlist["_id"]},
            {"$set": {"items": items, "updated_at": datetime.now(timezone.utc)}},
        )

        updated_doc = wishlists_coll.find_one({"_id": wishlist["_id"]})
        return cls.enrich_wishlist(updated_doc)

    @classmethod
    def move_to_cart(cls, user_id: str, product_id: str) -> Dict[str, Any]:
        """Moves an item from wishlist into the shopping cart."""
        # Add to cart
        cart_data = CartService.add_item(user_id=user_id, product_id=product_id, quantity=1)
        # Remove from wishlist
        wishlist_data = cls.remove_item(user_id=user_id, product_id=product_id)
        return {
            "cart": cart_data,
            "wishlist": wishlist_data,
        }
