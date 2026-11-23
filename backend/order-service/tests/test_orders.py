"""
Automated Pytest Suite for Nexora Order Management & Checkout.
"""

import pytest
from pydantic import ValidationError
from app.models.order_schema import ShippingAddress, CheckoutRequest, OrderStatusUpdate
from app.services.order_service import generate_order_number, OrderStatuses, OrderService


def test_order_number_format():
    """Verify order number is formatted as NEX-YYYY-XXXXXX."""
    num1 = generate_order_number()
    num2 = generate_order_number()

    assert num1.startswith("NEX-")
    assert len(num1.split("-")) == 3
    assert num1 != num2  # Must be unique


def test_shipping_address_schema_validation():
    """Verify phone and postal code validations."""
    with pytest.raises(ValidationError):
        ShippingAddress(
            full_name="Alex",
            phone="123",  # Too short (<10)
            street_address="Tech Park",
            city="Bengaluru",
            state="Karnataka",
            postal_code="560100",
        )

    valid_addr = ShippingAddress(
        full_name="Alex Ray",
        phone="+919876543210",
        street_address="Flat 101, Residency",
        city="Bengaluru",
        state="Karnataka",
        postal_code="560103",
    )
    assert valid_addr.full_name == "Alex Ray"


def test_order_statuses_cancellable_constraints():
    """Verify only pending and processing orders can be cancelled by customers."""
    assert OrderStatuses.PENDING in OrderStatuses.CANCELLABLE
    assert OrderStatuses.PROCESSING in OrderStatuses.CANCELLABLE
    assert OrderStatuses.SHIPPED not in OrderStatuses.CANCELLABLE
    assert OrderStatuses.DELIVERED not in OrderStatuses.CANCELLABLE


def test_order_status_update_validation():
    """Verify OrderStatusUpdate accepts valid transition statuses."""
    update = OrderStatusUpdate(status=OrderStatuses.SHIPPED, note="Courier dispatched")
    assert update.status == "shipped"
    assert update.note == "Courier dispatched"
