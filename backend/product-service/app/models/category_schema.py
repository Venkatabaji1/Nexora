"""
Pydantic Schemas for Electronics Categories.
"""

from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class CategoryBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, json_schema_extra={"example": "Laptops"})
    slug: Optional[str] = Field(None, json_schema_extra={"example": "laptops"})
    icon: Optional[str] = Field("Cpu", json_schema_extra={"example": "Laptop"})
    description: Optional[str] = Field("", json_schema_extra={"example": "High-performance laptops and ultrabooks."})


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    slug: Optional[str] = None
    icon: Optional[str] = None
    description: Optional[str] = None


class CategoryResponse(CategoryBase):
    id: str
    created_at: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
