"""
Automated Pytest Suite for Nexora Auth & User Service.
"""

import pytest
import jwt
from unittest.mock import patch, MagicMock
from bson import ObjectId
from app.services.auth_service import AuthService
from app.models.user import serialize_user, UserRoles, SellerStatus
from app.config.settings import settings
from app.main import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_password_hashing():
    """Verify bcrypt hashes properly and verifies match."""
    password = "SecurePassword@123"
    hashed = AuthService.hash_password(password)

    assert hashed != password
    assert AuthService.verify_password(password, hashed) is True
    assert AuthService.verify_password("WrongPassword", hashed) is False


def test_serialize_user():
    """Verify user serialization removes password_hash and formats id."""
    raw_user = {
        "_id": ObjectId(),
        "name": "Jane Doe",
        "email": "jane@example.com",
        "password_hash": "$2b$12$fakehash...",
        "role": UserRoles.CUSTOMER,
        "is_approved": True,
    }

    serialized = serialize_user(raw_user)
    assert "id" in serialized
    assert "_id" not in serialized
    assert "password_hash" not in serialized
    assert serialized["name"] == "Jane Doe"
    assert serialized["role"] == "customer"


def test_generate_and_decode_tokens():
    """Verify token generation produces valid JWTs with required claims."""
    user_id = ObjectId()
    user_doc = {
        "_id": user_id,
        "email": "alex@nexora.com",
        "name": "Alex Tech",
        "role": UserRoles.SELLER,
    }

    with patch("app.config.redis_client.RedisSessionManager.set_session", return_value=True):
        access_token, refresh_token, jti = AuthService.generate_tokens(user_doc)

    assert access_token is not None
    assert refresh_token is not None
    assert len(jti) > 0

    decoded = jwt.decode(access_token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    assert decoded["sub"] == str(user_id)
    assert decoded["email"] == "alex@nexora.com"
    assert decoded["role"] == UserRoles.SELLER
    assert decoded["jti"] == jti


def test_register_validation_missing_fields():
    """Verify registration fails with 400 when required fields are missing."""
    success, msg, data = AuthService.register_customer({
        "name": "Bob",
        "email": "",
        "password": "123",
        "confirm_password": "123"
    })
    assert success is False
    assert "required" in msg.lower()


def test_register_validation_mismatched_password():
    """Verify registration fails when passwords do not match."""
    success, msg, data = AuthService.register_customer({
        "name": "Bob",
        "email": "bob@example.com",
        "password": "Password123!",
        "confirm_password": "DifferentPassword123!"
    })
    assert success is False
    assert "do not match" in msg.lower()


def test_health_endpoint(client):
    """Verify /api/auth/health returns 200 OK."""
    response = client.get("/api/auth/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"
