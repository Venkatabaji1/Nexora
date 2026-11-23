"""
FastAPI Shopping Cart API Routes.
Mounted under /api/cart.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from app.models.cart_schema import CartItemAdd, CartItemUpdate, CartResponse
from app.services.cart_service import CartService
from app.dependencies.auth_deps import get_current_user

router = APIRouter(prefix="/api/cart", tags=["Shopping Cart"])


@router.get("", response_model=CartResponse)
def get_cart(current_user: dict = Depends(get_current_user)):
    """Retrieve the authenticated customer's current shopping cart."""
    return CartService.get_or_create_cart(user_id=current_user["id"])


@router.post("/items", response_model=CartResponse, status_code=status.HTTP_200_OK)
def add_to_cart(
    body: CartItemAdd,
    current_user: dict = Depends(get_current_user)
):
    """Add an electronic product item to the user's cart."""
    try:
        return CartService.add_item(
            user_id=current_user["id"],
            product_id=body.product_id,
            quantity=body.quantity,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/items/{product_id}", response_model=CartResponse)
def update_cart_item(
    product_id: str,
    body: CartItemUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update quantity for a cart item. Setting quantity to 0 removes the item."""
    return CartService.update_item_quantity(
        user_id=current_user["id"],
        product_id=product_id,
        quantity=body.quantity,
    )


@router.delete("/items/{product_id}", response_model=CartResponse)
def remove_cart_item(
    product_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Remove a product line item from the shopping cart."""
    return CartService.remove_item(
        user_id=current_user["id"],
        product_id=product_id,
    )


@router.delete("", response_model=CartResponse)
def clear_cart(current_user: dict = Depends(get_current_user)):
    """Clear all items from the shopping cart."""
    return CartService.clear_cart(user_id=current_user["id"])
