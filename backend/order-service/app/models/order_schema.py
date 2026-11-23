"""
Pydantic Schemas for Order Management, Checkout, and Tracking.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class ShippingAddress(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100, json_schema_extra={"example": "Ananya Sen"})
    phone: str = Field(..., min_length=10, max_length=15, json_schema_extra={"example": "+91-9876543210"})
    street_address: str = Field(..., min_length=5, max_length=200, json_schema_extra={"example": "Flat 402, Tech Towers, Outer Ring Road"})
    city: str = Field(..., min_length=2, max_length=100, json_schema_extra={"example": "Bengaluru"})
    state: str = Field(..., min_length=2, max_length=100, json_schema_extra={"example": "Karnataka"})
    postal_code: str = Field(..., min_length=5, max_length=10, json_schema_extra={"example": "560103"})
    country: str = Field(default="India", json_schema_extra={"example": "India"})


class CheckoutRequest(BaseModel):
    shipping_address: ShippingAddress
    payment_method: str = Field(default="Cash on Delivery", json_schema_extra={"example": "Cash on Delivery"})


class OrderStatusUpdate(BaseModel):
    status: str = Field(..., json_schema_extra={"example": "shipped"})
    note: Optional[str] = Field(None, json_schema_extra={"example": "Dispatched via BlueDart AWB# 8912739"})


class OrderCancelRequest(BaseModel):
    reason: Optional[str] = Field(None, json_schema_extra={"example": "Ordered wrong model variant"})


class OrderItem(BaseModel):
    product_id: str
    title: str
    brand: str
    price: float
    final_price: float
    quantity: int
    subtotal: float
    image: Optional[str] = None
    seller_id: str

    model_config = ConfigDict(from_attributes=True)


class StatusHistoryEntry(BaseModel):
    status: str
    timestamp: str
    note: Optional[str] = None


class OrderResponse(BaseModel):
    id: str
    order_number: str
    user_id: str
    customer_name: str
    customer_email: str
    items: List[OrderItem]
    shipping_address: ShippingAddress
    payment_method: str
    payment_status: str = "pending"
    order_status: str = "pending"
    subtotal: float
    discount_total: float
    shipping_fee: float
    final_total: float
    created_at: str
    updated_at: str
    status_history: List[StatusHistoryEntry] = []

    model_config = ConfigDict(from_attributes=True)


class OrderListResponse(BaseModel):
    orders: List[OrderResponse]
    total: int
    page: int
    limit: int
    total_pages: int
