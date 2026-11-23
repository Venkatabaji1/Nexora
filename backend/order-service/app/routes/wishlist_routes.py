"""
FastAPI Wishlist API Routes.
Mounted under /api/wishlist.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from app.models.wishlist_schema import WishlistResponse
from app.services.wishlist_service import WishlistService
from app.dependencies.auth_deps import get_current_user

router = APIRouter(prefix="/api/wishlist", tags=["Wishlist"])


@router.get("", response_model=WishlistResponse)
def get_wishlist(current_user: dict = Depends(get_current_user)):
    """Retrieve saved products for authenticated user."""
    return WishlistService.get_or_create_wishlist(user_id=current_user["id"])


@router.post("/items/{product_id}", response_model=WishlistResponse)
def add_to_wishlist(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Save an electronic product to user wishlist."""
    try:
        return WishlistService.add_item(user_id=current_user["id"], product_id=product_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/items/{product_id}", response_model=WishlistResponse)
def remove_from_wishlist(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Remove a product from user wishlist."""
    return WishlistService.remove_item(user_id=current_user["id"], product_id=product_id)


@router.post("/items/{product_id}/move-to-cart")
def move_item_to_cart(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Moves a saved product from the wishlist directly into the shopping cart."""
    try:
        return WishlistService.move_to_cart(user_id=current_user["id"], product_id=product_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
