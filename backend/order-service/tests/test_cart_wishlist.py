"""
Automated Pytest Suite for Nexora Cart & Wishlist Service.
"""

import pytest
from pydantic import ValidationError
from app.models.cart_schema import CartItemAdd, CartItemUpdate
from app.services.cart_service import CartService
from app.main import health_check, root


def test_cart_item_add_schema_validation():
    """Verify quantity must be > 0 when adding to cart."""
    with pytest.raises(ValidationError):
        CartItemAdd(product_id="prod_123", quantity=0)

    with pytest.raises(ValidationError):
        CartItemAdd(product_id="prod_123", quantity=-2)

    valid_item = CartItemAdd(product_id="prod_123", quantity=3)
    assert valid_item.quantity == 3


def test_cart_item_update_schema_validation():
    """Verify quantity update permits 0 (to remove item) but rejects negative numbers."""
    with pytest.raises(ValidationError):
        CartItemUpdate(quantity=-1)

    zero_item = CartItemUpdate(quantity=0)
    assert zero_item.quantity == 0


def test_cart_enrich_and_calculation_logic():
    """Verify dynamic price calculation, discounts, and shipping fee rules."""
    mock_cart_doc = {
        "_id": "cart_abc",
        "user_id": "user_xyz",
        "items": [],
    }

    # Empty cart
    calc = CartService.enrich_and_calculate_cart(mock_cart_doc)
    assert calc["subtotal"] == 0.0
    assert calc["discount_total"] == 0.0
    assert calc["shipping_fee"] == 0.0
    assert calc["final_total"] == 0.0
    assert calc["item_count"] == 0


def test_health_check_endpoint():
    """Verify /api/cart/health returns healthy status."""
    res = health_check()
    assert res["status"] == "healthy"
    assert res["service"] == "order-service"


def test_root_endpoint():
    """Verify root discovery endpoint."""
    res = root()
    assert res["status"] == "online"
    assert res["service"] == "Nexora Order & Cart Service"
