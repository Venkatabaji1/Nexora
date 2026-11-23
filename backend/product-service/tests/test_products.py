"""
Automated Pytest Suite for Nexora Product Service.
"""

import pytest
from bson import ObjectId
from app.services.product_service import generate_slug, serialize_product
from app.models.product_schema import ProductCreate
from pydantic import ValidationError
from app.main import health_check, root


def test_product_slug_generation():
    """Verify title converts to URL-friendly lowercase slug with hash suffix."""
    title = "Dell XPS 15 OLED (2026 Edition)!"
    slug = generate_slug(title)
    assert "dell-xps-15-oled-2026-edition" in slug
    assert " " not in slug
    assert "!" not in slug


def test_product_serialization_and_price_calc():
    """Verify final_price applies discount correctly and computes in_stock."""
    raw_doc = {
        "_id": ObjectId(),
        "title": "Sony WH-1000XM5",
        "description": "Industry leading noise canceling headphones.",
        "brand": "Sony",
        "category_id": "headphones",
        "price": 29990.0,
        "discount_percent": 10.0,
        "stock": 5,
        "images": ["https://example.com/sony.jpg"],
        "specifications": {"battery_life": "30h", "anc": True},
        "seller_id": "seller_123",
        "seller_name": "Sony Store",
        "average_rating": 4.8,
        "review_count": 12,
        "is_active": True,
    }

    serialized = serialize_product(raw_doc)
    assert "id" in serialized
    assert "_id" not in serialized
    # 29990 - 10% = 26991.0
    assert serialized["final_price"] == 26991.0
    assert serialized["in_stock"] is True
    assert serialized["stock"] == 5


def test_product_out_of_stock_serialization():
    """Verify in_stock is False when stock is 0."""
    raw_doc = {
        "_id": ObjectId(),
        "title": "NVIDIA RTX 4090",
        "price": 180000.0,
        "discount_percent": 0.0,
        "stock": 0,
    }
    serialized = serialize_product(raw_doc)
    assert serialized["in_stock"] is False
    assert serialized["stock"] == 0


def test_product_schema_validation_invalid_price():
    """Verify negative price is rejected by Pydantic validation."""
    with pytest.raises(ValidationError):
        ProductCreate(
            title="Mechanical Keyboard",
            description="RGB mechanical gaming keyboard with Cherry MX Red switches.",
            brand="Keychron",
            category_id="keyboards-and-mice",
            price=-500.0,  # Invalid
            discount_percent=0.0,
            stock=10,
        )


def test_product_schema_validation_invalid_discount():
    """Verify discount > 90% is rejected."""
    with pytest.raises(ValidationError):
        ProductCreate(
            title="Gaming Mouse",
            description="Ultra lightweight 8000Hz gaming mouse.",
            brand="Razer",
            category_id="keyboards-and-mice",
            price=4999.0,
            discount_percent=95.0,  # Invalid (>90%)
            stock=10,
        )


def test_health_check_endpoint():
    """Verify health check endpoint returns 200 payload."""
    res = health_check()
    assert res["status"] == "healthy"
    assert res["service"] == "product-service"


def test_root_endpoint():
    """Verify root discovery endpoint returns online status."""
    res = root()
    assert res["status"] == "online"
    assert res["service"] == "Nexora Product Service"
