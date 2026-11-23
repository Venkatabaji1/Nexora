"""
Pydantic Schemas for Shopping Cart.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class CartItemAdd(BaseModel):
    product_id: str = Field(..., min_length=1, json_schema_extra={"example": "6742589..."})
    quantity: int = Field(default=1, gt=0, json_schema_extra={"example": 1})


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=0, json_schema_extra={"example": 2})


class CartItemResponse(BaseModel):
    product_id: str
    title: str
    brand: str
    price: float
    discount_percent: float = 0.0
    final_price: float
    quantity: int
    subtotal: float
    image: Optional[str] = None
    stock: int = 0
    is_available: bool = True
    seller_id: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class CartResponse(BaseModel):
    id: str
    user_id: str
    items: List[CartItemResponse] = []
    subtotal: float = 0.0
    discount_total: float = 0.0
    shipping_fee: float = 0.0
    final_total: float = 0.0
    item_count: int = 0

    model_config = ConfigDict(from_attributes=True)
