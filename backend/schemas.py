"""
Pydantic schemas for request/response validation.

This module defines the Pydantic models used for API request validation
and response serialization.
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


# ============================================
# Ingredient Schemas
# ============================================

class IngredientBase(BaseModel):
    """Base schema for ingredient with common attributes."""
    name: str = Field(..., min_length=1, max_length=255, description="Ingredient name")
    amount: Optional[str] = Field(None, max_length=50, description="Amount of ingredient")
    unit: Optional[str] = Field(None, max_length=50, description="Unit of measurement")


class IngredientCreate(IngredientBase):
    """Schema for creating a new ingredient."""
    pass


class IngredientUpdate(BaseModel):
    """Schema for updating an ingredient."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    amount: Optional[str] = Field(None, max_length=50)
    unit: Optional[str] = Field(None, max_length=50)


class IngredientResponse(IngredientBase):
    """Schema for ingredient response."""
    id: int
    recipe_id: int

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Category Schemas
# ============================================

class CategoryBase(BaseModel):
    """Base schema for category with common attributes."""
    name: str = Field(..., min_length=1, max_length=100, description="Category name")
    description: Optional[str] = Field(None, description="Category description")


class CategoryCreate(CategoryBase):
    """Schema for creating a new category."""
    pass


class CategoryUpdate(BaseModel):
    """Schema for updating a category."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None


class CategoryResponse(CategoryBase):
    """Schema for category response."""
    id: int

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Recipe Schemas
# ============================================

class RecipeBase(BaseModel):
    """Base schema for recipe with common attributes."""
    title: str = Field(..., min_length=1, max_length=255, description="Recipe title")
    description: Optional[str] = Field(None, description="Recipe description")
    instructions: str = Field(..., min_length=1, description="Cooking instructions")
    prep_time: Optional[int] = Field(None, ge=0, description="Preparation time in minutes")
    cook_time: Optional[int] = Field(None, ge=0, description="Cooking time in minutes")
    servings: Optional[int] = Field(None, ge=1, description="Number of servings")


class RecipeCreate(RecipeBase):
    """Schema for creating a new recipe."""
    category_ids: List[int] = Field(default_factory=list, description="List of category IDs")
    ingredients: List[IngredientCreate] = Field(default_factory=list, description="List of ingredients")


class RecipeUpdate(BaseModel):
    """Schema for updating a recipe."""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    instructions: Optional[str] = Field(None, min_length=1)
    prep_time: Optional[int] = Field(None, ge=0)
    cook_time: Optional[int] = Field(None, ge=0)
    servings: Optional[int] = Field(None, ge=1)
    category_ids: Optional[List[int]] = None
    ingredients: Optional[List[IngredientCreate]] = None


class RecipeListResponse(RecipeBase):
    """Schema for recipe in list view (without full details)."""
    id: int
    created_at: datetime
    updated_at: datetime
    categories: List[CategoryResponse] = []

    model_config = ConfigDict(from_attributes=True)


class RecipeDetailResponse(RecipeBase):
    """Schema for detailed recipe response (with ingredients)."""
    id: int
    created_at: datetime
    updated_at: datetime
    categories: List[CategoryResponse] = []
    ingredients: List[IngredientResponse] = []

    model_config = ConfigDict(from_attributes=True)


# ============================================
# Error Response Schemas
# ============================================

class ErrorResponse(BaseModel):
    """Schema for error responses."""
    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Machine-readable error code")


class ValidationErrorDetail(BaseModel):
    """Schema for validation error details."""
    loc: List[str] = Field(..., description="Location of the error")
    msg: str = Field(..., description="Error message")
    type: str = Field(..., description="Error type")


class ValidationErrorResponse(BaseModel):
    """Schema for validation error responses."""
    detail: List[ValidationErrorDetail]
