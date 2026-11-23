"""
Order Management Business Logic for Nexora Order Service.
Handles checkout, atomic inventory reservation, order lifecycles, and cancellation.
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
from bson import ObjectId
from pymongo import ReturnDocument, DESCENDING
from app.config.db import get_orders_collection, get_db
from app.services.cart_service import CartService
from app.models.order_schema import CheckoutRequest, OrderStatusUpdate


class OrderStatuses:
    PENDING = "pending"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

    ALL = [PENDING, PROCESSING, SHIPPED, DELIVERED, CANCELLED]
    CANCELLABLE = [PENDING, PROCESSING]


def generate_order_number() -> str:
    """Generates a human-friendly unique order reference, e.g. NEX-2026-F9821A."""
    year = datetime.now().year
    suffix = uuid.uuid4().hex[:6].upper()
    return f"NEX-{year}-{suffix}"


def serialize_order(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not doc:
        return None
    o = dict(doc)
    o["id"] = str(o.pop("_id"))
    if "created_at" in o and isinstance(o["created_at"], datetime):
        o["created_at"] = o["created_at"].isoformat()
    if "updated_at" in o and isinstance(o["updated_at"], datetime):
        o["updated_at"] = o["updated_at"].isoformat()
    return o


class OrderService:

    @classmethod
    def checkout(
        cls,
        user_id: str,
        user_email: str,
        user_name: str,
        data: CheckoutRequest
    ) -> Dict[str, Any]:
        """Executes checkout: validates cart, atomically reserves stock, and places order."""
        # 1. Fetch live user cart
        cart = CartService.get_or_create_cart(user_id)
        cart_items = cart.get("items", [])

        if not cart_items:
            raise ValueError("Cannot checkout with an empty shopping cart.")

        # 2. Check stock availability for all items
        for it in cart_items:
            if not it.get("is_available", False) or it.get("stock", 0) < it.get("quantity", 1):
                raise ValueError(
                    f"Insufficient stock for '{it.get('title')}'. Only {it.get('stock', 0)} available."
                )

        products_coll = get_db()["products"]
        reserved_items = []

        # 3. Atomic stock deduction loop (Prevents overselling)
        try:
            for it in cart_items:
                product_id = it["product_id"]
                qty = it["quantity"]

                # Atomic check-and-decrement
                updated_prod = products_coll.find_one_and_update(
                    {"_id": ObjectId(product_id), "stock": {"$gte": qty}},
                    {"$inc": {"stock": -qty}, "$set": {"updated_at": datetime.now(timezone.utc)}},
                    return_document=ReturnDocument.AFTER,
                )

                if not updated_prod:
                    raise ValueError(f"Stock for '{it['title']}' changed during checkout. Please review cart.")

                reserved_items.append({"product_id": product_id, "quantity": qty})

        except Exception as e:
            # Rollback any reserved stock if transaction fails midway
            for r in reserved_items:
                try:
                    products_coll.update_one(
                        {"_id": ObjectId(r["product_id"])},
                        {"$inc": {"stock": r["quantity"]}},
                    )
                except Exception:
                    pass
            raise e

        # 4. Create Order Record in MongoDB
        now = datetime.now(timezone.utc)
        order_number = generate_order_number()

        order_items_doc = [
            {
                "product_id": it["product_id"],
                "title": it["title"],
                "brand": it["brand"],
                "price": it["price"],
                "final_price": it["final_price"],
                "quantity": it["quantity"],
                "subtotal": it["subtotal"],
                "image": it.get("image"),
                "seller_id": it.get("seller_id", ""),
            }
            for it in cart_items
        ]

        order_doc = {
            "order_number": order_number,
            "user_id": user_id,
            "customer_name": user_name or "Valued Customer",
            "customer_email": user_email,
            "items": order_items_doc,
            "shipping_address": data.shipping_address.model_dump(),
            "payment_method": data.payment_method,
            "payment_status": "pending",  # COD payment collected upon delivery
            "order_status": OrderStatuses.PENDING,
            "subtotal": cart["subtotal"],
            "discount_total": cart["discount_total"],
            "shipping_fee": cart["shipping_fee"],
            "final_total": cart["final_total"],
            "created_at": now,
            "updated_at": now,
            "status_history": [
                {
                    "status": OrderStatuses.PENDING,
                    "timestamp": now.isoformat(),
                    "note": "Order placed successfully. Awaiting merchant confirmation.",
                }
            ],
        }

        orders_coll = get_orders_collection()
        res = orders_coll.insert_one(order_doc)
        order_doc["_id"] = res.inserted_id

        # 5. Clear shopping cart
        CartService.clear_cart(user_id)

        return serialize_order(order_doc)

    @classmethod
    def get_user_orders(cls, user_id: str, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Retrieve paginated order history for the authenticated customer."""
        orders_coll = get_orders_collection()
        query = {"user_id": user_id}

        total = orders_coll.count_documents(query)
        skip = max(0, (page - 1) * limit)
        cursor = orders_coll.find(query).sort("created_at", DESCENDING).skip(skip).limit(limit)

        orders = [serialize_order(o) for o in cursor]
        return {
            "orders": orders,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
        }

    @classmethod
    def get_order_by_id(cls, order_id: str, user_id: str, user_role: str) -> Optional[Dict[str, Any]]:
        """Retrieve single order details with ownership verification."""
        try:
            orders_coll = get_orders_collection()
            order = orders_coll.find_one({"_id": ObjectId(order_id)})
            if not order:
                return None

            # Customer can only view own order
            if user_role == "customer" and order.get("user_id") != user_id:
                raise PermissionError("Access denied. You do not own this order.")

            # Seller can view order if it contains their products
            if user_role == "seller":
                has_seller_item = any(it.get("seller_id") == user_id for it in order.get("items", []))
                if not has_seller_item:
                    raise PermissionError("Access denied. This order does not contain your products.")

            return serialize_order(order)
        except PermissionError as pe:
            raise pe
        except Exception:
            return None

    @classmethod
    def cancel_order(
        cls,
        order_id: str,
        user_id: str,
        user_role: str,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """Cancels an order and atomically releases stock back to product inventory."""
        orders_coll = get_orders_collection()
        try:
            order = orders_coll.find_one({"_id": ObjectId(order_id)})
        except Exception:
            raise ValueError("Invalid order ID.")

        if not order:
            raise ValueError("Order not found.")

        # Permission check
        if user_role == "customer" and order.get("user_id") != user_id:
            raise PermissionError("Access denied.")

        current_status = order.get("order_status")
        if current_status not in OrderStatuses.CANCELLABLE and user_role != "admin":
            raise ValueError(f"Cannot cancel an order with status '{current_status}'.")

        # 1. Restore inventory in MongoDB
        products_coll = get_db()["products"]
        for it in order.get("items", []):
            try:
                products_coll.update_one(
                    {"_id": ObjectId(it["product_id"])},
                    {"$inc": {"stock": it["quantity"]}},
                )
            except Exception:
                pass

        # 2. Update order status
        now = datetime.now(timezone.utc)
        note = reason or "Cancelled by customer."
        history_entry = {
            "status": OrderStatuses.CANCELLED,
            "timestamp": now.isoformat(),
            "note": note,
        }

        orders_coll.update_one(
            {"_id": ObjectId(order_id)},
            {
                "$set": {
                    "order_status": OrderStatuses.CANCELLED,
                    "updated_at": now,
                },
                "$push": {"status_history": history_entry},
            },
        )

        updated_order = orders_coll.find_one({"_id": ObjectId(order_id)})
        return serialize_order(updated_order)

    @classmethod
    def update_order_status(
        cls,
        order_id: str,
        new_status: str,
        note: Optional[str] = None,
        user_role: str = "admin"
    ) -> Dict[str, Any]:
        """Admin or Seller updates fulfillment status along the lifecycle."""
        if new_status not in OrderStatuses.ALL:
            raise ValueError(f"Invalid status '{new_status}'. Must be one of: {OrderStatuses.ALL}")

        orders_coll = get_orders_collection()
        try:
            order = orders_coll.find_one({"_id": ObjectId(order_id)})
        except Exception:
            raise ValueError("Invalid order ID.")

        if not order:
            raise ValueError("Order not found.")

        now = datetime.now(timezone.utc)
        status_note = note or f"Status transitioned to '{new_status}'."

        update_fields: Dict[str, Any] = {
            "order_status": new_status,
            "updated_at": now,
        }

        # If delivered, update COD payment status to paid
        if new_status == OrderStatuses.DELIVERED:
            update_fields["payment_status"] = "paid"

        orders_coll.update_one(
            {"_id": ObjectId(order_id)},
            {
                "$set": update_fields,
                "$push": {
                    "status_history": {
                        "status": new_status,
                        "timestamp": now.isoformat(),
                        "note": status_note,
                    }
                },
            },
        )

        updated_order = orders_coll.find_one({"_id": ObjectId(order_id)})
        return serialize_order(updated_order)

    @classmethod
    def get_seller_orders(cls, seller_id: str, page: int = 1, limit: int = 20) -> Dict[str, Any]:
        """Seller Dashboard: Retrieve orders that contain items from this seller."""
        orders_coll = get_orders_collection()
        query = {"items.seller_id": seller_id}

        total = orders_coll.count_documents(query)
        skip = max(0, (page - 1) * limit)
        cursor = orders_coll.find(query).sort("created_at", DESCENDING).skip(skip).limit(limit)

        orders = [serialize_order(o) for o in cursor]
        return {
            "orders": orders,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
        }

    @classmethod
    def get_all_orders_admin(
        cls,
        status_filter: Optional[str] = None,
        page: int = 1,
        limit: int = 20
    ) -> Dict[str, Any]:
        """Admin Portal: Retrieve platform-wide orders with status filtering."""
        orders_coll = get_orders_collection()
        query: Dict[str, Any] = {}
        if status_filter:
            query["order_status"] = status_filter

        total = orders_coll.count_documents(query)
        skip = max(0, (page - 1) * limit)
        cursor = orders_coll.find(query).sort("created_at", DESCENDING).skip(skip).limit(limit)

        orders = [serialize_order(o) for o in cursor]
        return {
            "orders": orders,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1,
        }

    @classmethod
    def get_seller_stats(cls, seller_id: str) -> Dict[str, Any]:
        """Aggregate seller fulfillment, sales volume, and gross earnings dynamically."""
        orders_coll = get_orders_collection()
        pipeline = [
            {"$match": {"items.seller_id": seller_id}},
            {"$unwind": "$items"},
            {"$match": {"items.seller_id": seller_id}},
            {"$group": {
                "_id": None,
                "total_items_sold": {"$sum": "$items.quantity"},
                "total_revenue": {"$sum": "$items.subtotal"},
            }}
        ]
        res = list(orders_coll.aggregate(pipeline))
        revenue = res[0]["total_revenue"] if res else 0.0
        items_sold = res[0]["total_items_sold"] if res else 0
        total_orders = orders_coll.count_documents({"items.seller_id": seller_id})
        pending_fulfillment = orders_coll.count_documents({
            "items.seller_id": seller_id,
            "order_status": {"$in": ["pending", "processing"]}
        })
        completed_orders = orders_coll.count_documents({
            "items.seller_id": seller_id,
            "order_status": "delivered"
        })
        return {
            "total_revenue": round(float(revenue), 2),
            "total_orders": total_orders,
            "items_sold": int(items_sold),
            "pending_fulfillment": pending_fulfillment,
            "completed_orders": completed_orders,
        }

    @classmethod
    def get_admin_stats(cls) -> Dict[str, Any]:
        """Aggregate platform-wide order count, gross revenue, and status breakdown dynamically."""
        orders_coll = get_orders_collection()
        pipeline = [
            {"$match": {"order_status": {"$ne": "cancelled"}}},
            {"$group": {
                "_id": None,
                "gross_revenue": {"$sum": "$total_amount"},
            }}
        ]
        res = list(orders_coll.aggregate(pipeline))
        gross_revenue = res[0]["gross_revenue"] if res else 0.0
        total_orders = orders_coll.count_documents({})

        status_counts = {}
        for st in OrderStatuses.ALL:
            status_counts[st] = orders_coll.count_documents({"order_status": st})

        return {
            "gross_revenue": round(float(gross_revenue), 2),
            "total_orders": total_orders,
            "status_breakdown": status_counts,
        }
