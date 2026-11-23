"""
FastAPI Product and Reviews API Routes.
Mounted under /api/products.
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from app.models.product_schema import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
    ReviewCreate,
    ReviewResponse,
    StockReservationRequest,
)
from app.services.product_service import ProductService
from app.dependencies.auth_deps import get_current_user, require_roles

router = APIRouter(prefix="/api/products", tags=["Products"])


# -------------------------------------------------------------
# Public Catalog Routes
# -------------------------------------------------------------
@router.get("", response_model=ProductListResponse)
def list_products(
    search: Optional[str] = Query(None, description="Keyword search across title, brand, description"),
    category_id: Optional[str] = Query(None, description="Category slug or ID"),
    brand: Optional[str] = Query(None, description="Brand filter"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price filter"),
    min_rating: Optional[float] = Query(None, ge=0, le=5, description="Minimum average rating"),
    in_stock_only: bool = Query(False, description="Filter only available stock"),
    sort_by: str = Query("newest", pattern="^(newest|price_asc|price_desc|rating)$"),
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
):
    """Public: Browse and filter electronic products with pagination."""
    return ProductService.get_products(
        search=search,
        category_id=category_id,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        in_stock_only=in_stock_only,
        sort_by=sort_by,
        page=page,
        limit=limit,
    )


@router.get("/seller/my-products", response_model=ProductListResponse)
def get_my_products(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(require_roles(["seller", "admin"])),
):
    """Seller Dashboard: View products belonging to authenticated seller."""
    return ProductService.get_seller_products(seller_id=current_user["id"], page=page, limit=limit)


@router.get("/seller/stats")
def get_seller_stats(
    current_user: dict = Depends(require_roles(["seller", "admin"])),
):
    """Seller Dashboard: Aggregate product and inventory metrics."""
    return ProductService.get_seller_stats(seller_id=current_user["id"])


@router.get("/admin/stats")
def get_admin_catalog_stats(
    current_user: dict = Depends(require_roles(["admin"])),
):
    """Admin Dashboard: Global catalog counts and inventory totals."""
    return ProductService.get_catalog_stats()


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: str):
    """Public: View full product details and specifications."""
    product = ProductService.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    return product


# -------------------------------------------------------------
# Seller & Admin Management Routes
# -------------------------------------------------------------
@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    current_user: dict = Depends(require_roles(["seller", "admin"])),
):
    """Seller & Admin: Add a new product to MongoDB catalog."""
    seller_id = current_user["id"]
    seller_name = current_user.get("name") or "Verified Seller"
    return ProductService.create_product(seller_id=seller_id, seller_name=seller_name, data=data)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: str,
    data: ProductUpdate,
    current_user: dict = Depends(require_roles(["seller", "admin"])),
):
    """Seller (Owner) or Admin: Update product details and inventory."""
    success, message, updated = ProductService.update_product(
        product_id=product_id,
        user_id=current_user["id"],
        user_role=current_user["role"],
        data=data,
    )
    if not success:
        if "Permission denied" in message:
            raise HTTPException(status_code=403, detail=message)
        raise HTTPException(status_code=404, detail=message)
    return updated


@router.delete("/{product_id}", status_code=status.HTTP_200_OK)
def delete_product(
    product_id: str,
    current_user: dict = Depends(require_roles(["seller", "admin"])),
):
    """Seller (Owner) or Admin: Delete product from catalog."""
    success, message = ProductService.delete_product(
        product_id=product_id,
        user_id=current_user["id"],
        user_role=current_user["role"],
    )
    if not success:
        if "Permission denied" in message:
            raise HTTPException(status_code=403, detail=message)
        raise HTTPException(status_code=404, detail=message)
    return {"success": True, "message": message}


# -------------------------------------------------------------
# Stock Reservation (Internal & Order Service Endpoint)
# -------------------------------------------------------------
@router.post("/{product_id}/reserve-stock", response_model=ProductResponse)
def reserve_stock(
    product_id: str,
    body: StockReservationRequest,
):
    """Atomically validates and reserves stock for an order."""
    success, message, updated = ProductService.reserve_stock(product_id, body.quantity)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    return updated


@router.post("/{product_id}/release-stock", status_code=status.HTTP_200_OK)
def release_stock(
    product_id: str,
    body: StockReservationRequest,
):
    """Restores stock upon order cancellation."""
    ProductService.release_stock(product_id, body.quantity)
    return {"success": True, "message": "Stock released."}


# -------------------------------------------------------------
# Reviews and Ratings
# -------------------------------------------------------------
@router.post("/{product_id}/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def submit_review(
    product_id: str,
    body: ReviewCreate,
    current_user: dict = Depends(require_roles(["customer", "admin"])),
):
    """Customer: Post a product review and rating."""
    success, message, review = ProductService.add_review(
        product_id=product_id,
        user_id=current_user["id"],
        user_name=current_user.get("name", "Customer"),
        data=body,
    )
    if not success:
        raise HTTPException(status_code=400, detail=message)
    return review


@router.get("/{product_id}/reviews", response_model=List[ReviewResponse])
def get_product_reviews(product_id: str):
    """Public: Retrieve all customer reviews for a product."""
    return ProductService.get_product_reviews(product_id)
