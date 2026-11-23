"""
Pydantic Schemas for Customer Wishlist.
"""

from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class WishlistItemResponse(BaseModel):
    product_id: str
    title: str
    brand: str
    price: float
    final_price: float
    discount_percent: float = 0.0
    image: Optional[str] = None
    in_stock: bool = True
    stock: int = 0
    added_at: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class WishlistResponse(BaseModel):
    id: str
    user_id: str
    items: List[WishlistItemResponse] = []
    item_count: int = 0

    model_config = ConfigDict(from_attributes=True)
