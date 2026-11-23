"""
Pydantic Schemas for Products, Inventory, and Reviews.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class ProductBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200, json_schema_extra={"example": "MacBook Pro 16 M3 Max"})
    description: str = Field(..., min_length=10, json_schema_extra={"example": "Apple M3 Max chip with 16-core CPU and 40-core GPU, 48GB unified memory, 1TB SSD."})
    brand: str = Field(..., min_length=2, max_length=100, json_schema_extra={"example": "Apple"})
    category_id: str = Field(..., json_schema_extra={"example": "laptops"})
    price: float = Field(..., gt=0, json_schema_extra={"example": 349900.0})
    discount_percent: float = Field(default=0.0, ge=0.0, le=90.0, json_schema_extra={"example": 5.0})
    stock: int = Field(default=1, ge=0, json_schema_extra={"example": 15})
    images: List[str] = Field(default_factory=list, json_schema_extra={"example": ["https://images.unsplash.com/photo-1517336714731-489689fd1ca8"]})
    specifications: Dict[str, Any] = Field(
        default_factory=dict,
        json_schema_extra={"example": {"processor": "Apple M3 Max", "ram": "48GB", "storage": "1TB SSD", "screen_size": "16.2 inch"}}
    )
    is_active: bool = Field(default=True)


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    brand: Optional[str] = None
    category_id: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    discount_percent: Optional[float] = Field(None, ge=0.0, le=90.0)
    stock: Optional[int] = Field(None, ge=0)
    images: Optional[List[str]] = None
    specifications: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    id: str
    slug: str
    final_price: float
    seller_id: str
    seller_name: Optional[str] = "Nexora Verified Seller"
    average_rating: float = 0.0
    review_count: int = 0
    in_stock: bool = True
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ProductListResponse(BaseModel):
    products: List[ProductResponse]
    total: int
    page: int
    limit: int
    total_pages: int


class ReviewCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5, json_schema_extra={"example": 5})
    comment: str = Field(..., min_length=3, max_length=1000, json_schema_extra={"example": "Incredible performance and battery life for coding."})


class ReviewResponse(BaseModel):
    id: str
    product_id: str
    user_id: str
    user_name: str
    rating: int
    comment: str
    created_at: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class StockReservationRequest(BaseModel):
    quantity: int = Field(..., gt=0, json_schema_extra={"example": 1})
