"""
Shopping Cart Business Logic for Nexora Order Service.
Calculates dynamic pricing, discounts, shipping, and validates live stock against MongoDB.
"""

from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from bson import ObjectId
from app.config.db import get_carts_collection, get_db


def fetch_live_product(product_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve live product record from MongoDB to verify price and stock."""
    try:
        products_coll = get_db()["products"]
        return products_coll.find_one({"_id": ObjectId(product_id), "is_active": True})
    except Exception:
        return None


class CartService:

    @classmethod
    def get_or_create_cart(cls, user_id: str) -> Dict[str, Any]:
        """Fetch existing user cart from MongoDB or initialize a new empty cart."""
        carts_coll = get_carts_collection()
        cart_doc = carts_coll.find_one({"user_id": user_id})

        if not cart_doc:
            now = datetime.now(timezone.utc)
            new_cart = {
                "user_id": user_id,
                "items": [],
                "created_at": now,
                "updated_at": now,
            }
            res = carts_coll.insert_one(new_cart)
            cart_doc = {**new_cart, "_id": res.inserted_id}

        return cls.enrich_and_calculate_cart(cart_doc)

    @classmethod
    def enrich_and_calculate_cart(cls, cart_doc: Dict[str, Any]) -> Dict[str, Any]:
        """Populates live product details and calculates pricing dynamically."""
        raw_items = cart_doc.get("items", [])
        enriched_items = []

        subtotal = 0.0
        discount_total = 0.0
        item_count = 0

        for it in raw_items:
            product_id = it.get("product_id")
            quantity = it.get("quantity", 1)

            product = fetch_live_product(product_id)
            if not product:
                continue

            price = float(product.get("price", 0.0))
            discount = float(product.get("discount_percent", 0.0))
            final_price = round(price * (1.0 - (discount / 100.0)), 2)
            stock = int(product.get("stock", 0))

            item_subtotal = round(final_price * quantity, 2)
            item_discount = round((price - final_price) * quantity, 2)

            subtotal += round(price * quantity, 2)
            discount_total += item_discount
            item_count += quantity

            images = product.get("images", [])
            image_url = images[0] if images else None

            enriched_items.append({
                "product_id": str(product["_id"]),
                "title": product.get("title", ""),
                "brand": product.get("brand", ""),
                "price": price,
                "discount_percent": discount,
                "final_price": final_price,
                "quantity": quantity,
                "subtotal": item_subtotal,
                "image": image_url,
                "stock": stock,
                "is_available": stock >= quantity and stock > 0,
                "seller_id": str(product.get("seller_id", "")),
            })

        # Calculate shipping: free if final items total >= 499, otherwise 49
        items_net_total = subtotal - discount_total
        shipping_fee = 0.0 if (items_net_total >= 499.0 or item_count == 0) else 49.0
        final_total = round(items_net_total + shipping_fee, 2)

        return {
            "id": str(cart_doc.get("_id")),
            "user_id": cart_doc.get("user_id"),
            "items": enriched_items,
            "subtotal": round(subtotal, 2),
            "discount_total": round(discount_total, 2),
            "shipping_fee": shipping_fee,
            "final_total": final_total,
            "item_count": item_count,
        }

    @classmethod
    def add_item(cls, user_id: str, product_id: str, quantity: int = 1) -> Dict[str, Any]:
        """Add product to user cart or increment quantity if already present."""
        product = fetch_live_product(product_id)
        if not product:
            raise ValueError("Product not found or is currently inactive.")

        available_stock = int(product.get("stock", 0))
        if available_stock <= 0:
            raise ValueError("Product is currently out of stock.")

        carts_coll = get_carts_collection()
        cart = carts_coll.find_one({"user_id": user_id})

        if not cart:
            cls.get_or_create_cart(user_id)
            cart = carts_coll.find_one({"user_id": user_id})

        items = cart.get("items", [])
        existing_item = next((it for it in items if it["product_id"] == product_id), None)

        if existing_item:
            new_qty = existing_item["quantity"] + quantity
            if new_qty > available_stock:
                new_qty = available_stock
            existing_item["quantity"] = new_qty
        else:
            add_qty = min(quantity, available_stock)
            items.append({"product_id": product_id, "quantity": add_qty})

        carts_coll.update_one(
            {"_id": cart["_id"]},
            {"$set": {"items": items, "updated_at": datetime.now(timezone.utc)}},
        )

        updated_cart = carts_coll.find_one({"_id": cart["_id"]})
        return cls.enrich_and_calculate_cart(updated_cart)

    @classmethod
    def update_item_quantity(cls, user_id: str, product_id: str, quantity: int) -> Dict[str, Any]:
        """Update quantity of an existing cart item. Removes item if quantity == 0."""
        carts_coll = get_carts_collection()
        cart = carts_coll.find_one({"user_id": user_id})
        if not cart:
            return cls.get_or_create_cart(user_id)

        items = cart.get("items", [])

        if quantity <= 0:
            # Remove item
            items = [it for it in items if it["product_id"] != product_id]
        else:
            product = fetch_live_product(product_id)
            available_stock = int(product.get("stock", 0)) if product else 0
            capped_qty = min(quantity, available_stock) if available_stock > 0 else quantity

            for it in items:
                if it["product_id"] == product_id:
                    it["quantity"] = capped_qty
                    break

        carts_coll.update_one(
            {"_id": cart["_id"]},
            {"$set": {"items": items, "updated_at": datetime.now(timezone.utc)}},
        )

        updated_cart = carts_coll.find_one({"_id": cart["_id"]})
        return cls.enrich_and_calculate_cart(updated_cart)

    @classmethod
    def remove_item(cls, user_id: str, product_id: str) -> Dict[str, Any]:
        """Remove a product line item from the cart."""
        carts_coll = get_carts_collection()
        cart = carts_coll.find_one({"user_id": user_id})
        if not cart:
            return cls.get_or_create_cart(user_id)

        items = [it for it in cart.get("items", []) if it["product_id"] != product_id]

        carts_coll.update_one(
            {"_id": cart["_id"]},
            {"$set": {"items": items, "updated_at": datetime.now(timezone.utc)}},
        )

        updated_cart = carts_coll.find_one({"_id": cart["_id"]})
        return cls.enrich_and_calculate_cart(updated_cart)

    @classmethod
    def clear_cart(cls, user_id: str) -> Dict[str, Any]:
        """Clear all items from user cart."""
        carts_coll = get_carts_collection()
        carts_coll.update_one(
            {"user_id": user_id},
            {"$set": {"items": [], "updated_at": datetime.now(timezone.utc)}},
        )
        return cls.get_or_create_cart(user_id)
