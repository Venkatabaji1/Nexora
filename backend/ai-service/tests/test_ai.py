"""
Automated Pytest Suite for Nexora AI & Recommendations Service.
Verifies Query Intent Parsing, Grounded Product Summaries, Suggestions, and Service Endpoints.
"""

import os
os.environ["TESTING"] = "1"

import pytest
from bson import ObjectId
from app.services.intent_service import IntentService
from app.services.recommendation_service import serialize_summary
from app.services.chat_service import ChatService
from app.main import health_check, root


def test_intent_parser_category_budget_and_specs():
    """Verify natural language extraction for laptops with budget and RAM."""
    query = "Find me a gaming laptop under 85000 with 16gb ram"
    intent = IntentService.parse_query(query)

    assert intent["category"] == "laptops"
    assert intent["max_price"] == 85000.0
    assert "16gb" in intent["features"]
    assert intent["sort_preference"] == "rating"


def test_intent_parser_brand_range_and_features():
    """Verify brand extraction, price range, and audio features."""
    query = "Sony headphones between 15k and 30k with noise cancelling"
    intent = IntentService.parse_query(query)

    assert intent["brand"] == "Sony"
    assert intent["category"] == "headphones"
    assert intent["min_price"] == 15000.0
    assert intent["max_price"] == 30000.0
    assert "noise cancelling" in intent["features"]


def test_intent_parser_k_multiplier_and_cheapest_sort():
    """Verify '5k' translates to 5000 and 'cheapest' sets price_asc."""
    query = "Show cheapest smartwatch below 5k with amoled"
    intent = IntentService.parse_query(query)

    assert intent["category"] == "smartwatches"
    assert intent["max_price"] == 5000.0
    assert "amoled" in intent["features"]
    assert intent["sort_preference"] == "price_asc"


def test_product_summary_serialization():
    """Verify raw product serialization calculates final_price and formats key_specs."""
    mock_doc = {
        "_id": ObjectId(),
        "title": "MacBook Air M3",
        "brand": "Apple",
        "category_id": "laptops",
        "price": 114900.0,
        "discount_percent": 10.0,
        "stock": 12,
        "average_rating": 4.9,
        "review_count": 28,
        "images": ["https://images.unsplash.com/photo-1517336714731-489689fd1ca8"],
        "specifications": {
            "processor": "Apple M3",
            "ram": "16GB Unified",
            "storage": "512GB SSD",
        },
    }

    summary = serialize_summary(mock_doc)

    assert summary["id"] == str(mock_doc["_id"])
    assert summary["title"] == "MacBook Air M3"
    assert summary["brand"] == "Apple"
    assert summary["price"] == 114900.0
    # 114900 - 10% = 103410.0
    assert summary["final_price"] == 103410.0
    assert summary["in_stock"] is True
    assert len(summary["key_specs"]) == 3
    assert "Processor: Apple M3" in summary["key_specs"]


def test_ai_synthesizer_grounded_dynamic_response():
    """Verify grounded markdown synthesis format with dynamic products."""
    products = [
        {
            "id": "1",
            "title": "Sony WH-1000XM5",
            "brand": "Sony",
            "category_id": "headphones",
            "price": 29990.0,
            "discount_percent": 10.0,
            "final_price": 26991.0,
            "average_rating": 4.8,
            "review_count": 52,
            "in_stock": True,
            "key_specs": ["ANC: Yes", "Battery: 30 Hours"],
        }
    ]

    intent = {"category": "headphones", "brand": "Sony", "max_price": 30000.0}
    response_text = ChatService._synthesize_response("Best Sony headphones under 30000", intent, products)

    assert "Sony WH-1000XM5" in response_text
    assert "₹26,991.00" in response_text
    assert "★ 4.8" in response_text
    assert "ANC: Yes" in response_text


def test_suggestions_generator_category_affinity():
    """Verify prompt suggestion pills adapt to category context."""
    laptop_suggestions = ChatService._generate_suggestions({"category": "laptops"}, [])
    assert any("Laptops" in s for s in laptop_suggestions)

    headphone_suggestions = ChatService._generate_suggestions({"category": "headphones"}, [])
    assert any("Headphones" in s or "earbuds" in s for s in headphone_suggestions)


def test_ai_service_health_endpoint():
    """Verify health endpoint metadata."""
    res = health_check()
    assert res["status"] == "healthy"
    assert res["service"] == "ai-service"
    assert res["port"] == 5004
