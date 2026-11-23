"""
Pydantic Schemas for Nexora AI Service.
Handles Chatbot queries, Intent Parsing, and Dynamic Recommendations.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class ProductSummary(BaseModel):
    id: str
    title: str
    brand: str
    category_id: str
    price: float
    discount_percent: float = 0.0
    final_price: float
    average_rating: float = 0.0
    review_count: int = 0
    in_stock: bool = True
    image: Optional[str] = None
    key_specs: List[str] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, json_schema_extra={"example": "Best gaming laptop under 100000 with 16GB RAM"})
    conversation_id: Optional[str] = None
    user_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    reply: str
    recommended_products: List[ProductSummary] = Field(default_factory=list)
    intent: Optional[Dict[str, Any]] = None
    suggested_queries: List[str] = Field(default_factory=list)
    conversation_id: str


class RecommendationsResponse(BaseModel):
    source: str = Field(..., json_schema_extra={"example": "content_similarity"})
    products: List[ProductSummary]
    total: int


class IntentParseRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)


class IntentParseResponse(BaseModel):
    original_query: str
    category: Optional[str] = None
    brand: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    features: List[str] = Field(default_factory=list)
    sort_preference: Optional[str] = None
