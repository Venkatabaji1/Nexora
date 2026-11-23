"""
FastAPI AI Service Routes for Nexora.
Mounted under /api/ai.
"""

from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status
from app.models.ai_schema import (
    ChatRequest,
    ChatResponse,
    RecommendationsResponse,
    IntentParseRequest,
    IntentParseResponse,
    ProductSummary,
)
from app.services.chat_service import ChatService
from app.services.recommendation_service import RecommendationService
from app.services.intent_service import IntentService

router = APIRouter(prefix="/api/ai", tags=["AI & Recommendations"])


@router.post("/chat", response_model=ChatResponse)
def chat_with_assistant(body: ChatRequest):
    """
    Interactive AI Shopping Assistant:
    Parses intent, retrieves matching dynamic electronics from MongoDB, and generates grounded advice.
    """
    try:
        return ChatService.generate_chat_response(
            message=body.message,
            conversation_id=body.conversation_id,
            user_id=body.user_id,
            context=body.context,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Chat error: {str(e)}")


@router.get("/recommendations", response_model=RecommendationsResponse)
def get_recommendations(
    product_id: Optional[str] = Query(None, description="Current product ID for content-based similarity"),
    limit: int = Query(4, ge=1, le=20),
):
    """
    Dynamic Recommendations:
    If product_id provided, calculates content-based similarity (category, brand, price proximity).
    Otherwise returns trending products.
    """
    if product_id:
        items = RecommendationService.get_content_recommendations(product_id=product_id, limit=limit)
        source = "content_similarity"
    else:
        items = RecommendationService.get_trending_products(limit=limit)
        source = "trending_popular"

    return {
        "source": source,
        "products": items,
        "total": len(items),
    }


@router.get("/recommendations/for-user", response_model=RecommendationsResponse)
def get_user_recommendations(
    user_id: str = Query(..., description="Target customer user ID"),
    limit: int = Query(4, ge=1, le=20),
):
    """
    Personalized Recommendations:
    Evaluates customer's prior order items to prioritize categories and top-rated electronics.
    """
    items = RecommendationService.get_user_recommendations(user_id=user_id, limit=limit)
    return {
        "source": "personalized_history",
        "products": items,
        "total": len(items),
    }


@router.get("/recommendations/trending", response_model=RecommendationsResponse)
def get_trending_recommendations(
    limit: int = Query(6, ge=1, le=20),
):
    """Returns top rated in-stock electronics products across Nexora."""
    items = RecommendationService.get_trending_products(limit=limit)
    return {
        "source": "trending",
        "products": items,
        "total": len(items),
    }


@router.post("/parse-intent", response_model=IntentParseResponse)
def parse_query_intent(body: IntentParseRequest):
    """Parses natural language input to extracted constraints (category, brand, price, features)."""
    parsed = IntentService.parse_query(body.query)
    return parsed
