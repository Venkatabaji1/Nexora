"""
FastAPI Category API Routes.
Mounted under /api/categories.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from app.models.category_schema import CategoryCreate, CategoryUpdate, CategoryResponse
from app.services.category_service import CategoryService
from app.dependencies.auth_deps import require_roles

router = APIRouter(prefix="/api/categories", tags=["Categories"])


@router.get("", response_model=List[CategoryResponse])
def get_categories():
    """Public: List all active categories."""
    return CategoryService.get_all_categories()


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: str):
    """Public: Get category by ID."""
    cat = CategoryService.get_category_by_id(category_id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found.")
    return cat


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate,
    current_user: dict = Depends(require_roles(["admin"]))
):
    """Admin Only: Add new electronic category."""
    try:
        return CategoryService.create_category(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: str,
    data: CategoryUpdate,
    current_user: dict = Depends(require_roles(["admin"]))
):
    """Admin Only: Update category details."""
    cat = CategoryService.update_category(category_id, data)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found.")
    return cat


@router.delete("/{category_id}", status_code=status.HTTP_200_OK)
def delete_category(
    category_id: str,
    current_user: dict = Depends(require_roles(["admin"]))
):
    """Admin Only: Delete category."""
    success = CategoryService.delete_category(category_id)
    if not success:
        raise HTTPException(status_code=404, detail="Category not found or could not be deleted.")
    return {"success": True, "message": "Category deleted successfully."}
