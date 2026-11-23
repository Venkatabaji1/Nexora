"""
FastAPI Order Management API Routes.
Mounted under /api/orders.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from app.models.order_schema import (
    CheckoutRequest,
    OrderStatusUpdate,
    OrderCancelRequest,
    OrderResponse,
    OrderListResponse,
)
from app.services.order_service import OrderService
from app.dependencies.auth_deps import get_current_user

router = APIRouter(prefix="/api/orders", tags=["Orders"])


@router.post("/checkout", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def checkout_order(
    body: CheckoutRequest,
    current_user: dict = Depends(get_current_user)
):
    """Place an order: reserves inventory atomically, creates order, and clears cart."""
    try:
        return OrderService.checkout(
            user_id=current_user["id"],
            user_email=current_user.get("email", ""),
            user_name=current_user.get("name", "Customer"),
            data=body,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Checkout failed: {str(e)}")


@router.get("/my-orders", response_model=OrderListResponse)
def get_my_orders(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    current_user: dict = Depends(get_current_user)
):
    """Customer: View personal order history."""
    return OrderService.get_user_orders(user_id=current_user["id"], page=page, limit=limit)


@router.get("/seller/my-orders", response_model=OrderListResponse)
def get_seller_orders(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    current_user: dict = Depends(get_current_user)
):
    """Seller Dashboard: View orders containing products sold by this seller."""
    if current_user.get("role") not in ["seller", "admin"]:
        raise HTTPException(status_code=403, detail="Seller authorization required.")
    return OrderService.get_seller_orders(seller_id=current_user["id"], page=page, limit=limit)


@router.get("/seller/stats")
def get_seller_order_stats(
    current_user: dict = Depends(get_current_user)
):
    """Seller Dashboard: Dynamic fulfillment and revenue metrics."""
    if current_user.get("role") not in ["seller", "admin"]:
        raise HTTPException(status_code=403, detail="Seller authorization required.")
    return OrderService.get_seller_stats(seller_id=current_user["id"])


@router.get("/admin/all", response_model=OrderListResponse)
def get_admin_orders(
    status: Optional[str] = Query(None, description="Filter by order status"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """Admin Portal: View all platform orders."""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin authorization required.")
    return OrderService.get_all_orders_admin(status_filter=status, page=page, limit=limit)


@router.get("/admin/stats")
def get_admin_order_stats(
    current_user: dict = Depends(get_current_user)
):
    """Admin Dashboard: Global platform order volume and gross revenue."""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin authorization required.")
    return OrderService.get_admin_stats()


@router.get("/{order_id}", response_model=OrderResponse)
def get_order_details(
    order_id: str,
    current_user: dict = Depends(get_current_user)
):
    """View single order details with ownership verification."""
    try:
        order = OrderService.get_order_by_id(
            order_id=order_id,
            user_id=current_user["id"],
            user_role=current_user.get("role", "customer"),
        )
        if not order:
            raise HTTPException(status_code=404, detail="Order not found.")
        return order
    except PermissionError as pe:
        raise HTTPException(status_code=403, detail=str(pe))


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: str,
    body: Optional[OrderCancelRequest] = None,
    current_user: dict = Depends(get_current_user)
):
    """Cancel an eligible order and atomically release stock back to inventory."""
    try:
        reason = body.reason if body else None
        return OrderService.cancel_order(
            order_id=order_id,
            user_id=current_user["id"],
            user_role=current_user.get("role", "customer"),
            reason=reason,
        )
    except PermissionError as pe:
        raise HTTPException(status_code=403, detail=str(pe))
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))


@router.put("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: str,
    body: OrderStatusUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Admin or Seller updates fulfillment status along the lifecycle."""
    if current_user.get("role") not in ["admin", "seller"]:
        raise HTTPException(status_code=403, detail="Authorization required to update status.")

    try:
        return OrderService.update_order_status(
            order_id=order_id,
            new_status=body.status,
            note=body.note,
            user_role=current_user.get("role"),
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
