"""
API routes for recipe management.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from database import get_db
from models import Recipe, Category, Ingredient
from schemas import (
    RecipeCreate,
    RecipeUpdate,
    RecipeListResponse,
    RecipeDetailResponse,
    ErrorResponse
)

router = APIRouter(prefix="/api/recipes", tags=["recipes"])


@router.get(
    "",
    response_model=List[RecipeListResponse],
    status_code=status.HTTP_200_OK,
    summary="List all recipes",
    description="Retrieve a list of all recipes. Optionally filter by category.",
    responses={
        200: {"description": "Successfully retrieved recipes"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def list_recipes(
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    db: Session = Depends(get_db)
):
    """
    Get all recipes, optionally filtered by category.

    Args:
        category_id: Optional category ID to filter recipes
        db: Database session

    Returns:
        List[RecipeListResponse]: List of recipes

    Raises:
        HTTPException: 500 if database error occurs
    """
    try:
        query = db.query(Recipe)

        # Apply category filter if provided
        if category_id is not None:
            query = query.join(Recipe.categories).filter(Category.id == category_id)

        recipes = query.order_by(Recipe.created_at.desc()).all()
        return recipes

    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred: {str(e)}"
        )


@router.get(
    "/{id}",
    response_model=RecipeDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a specific recipe",
    description="Retrieve detailed information about a specific recipe including ingredients.",
    responses={
        200: {"description": "Successfully retrieved recipe"},
        404: {"model": ErrorResponse, "description": "Recipe not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_recipe(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific recipe by ID with all details including ingredients.

    Args:
        id: Recipe ID
        db: Database session

    Returns:
        RecipeDetailResponse: Detailed recipe information

    Raises:
        HTTPException: 404 if recipe not found
        HTTPException: 500 if database error occurs
    """
    try:
        recipe = db.query(Recipe).filter(Recipe.id == id).first()

        if not recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id {id} not found"
            )

        return recipe

    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred: {str(e)}"
        )


@router.post(
    "",
    response_model=RecipeDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new recipe",
    description="Create a new recipe with ingredients and categories.",
    responses={
        201: {"description": "Recipe created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid input data"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def create_recipe(
    recipe: RecipeCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new recipe with ingredients and categories.

    Args:
        recipe: Recipe data to create
        db: Database session

    Returns:
        RecipeDetailResponse: The created recipe with all details

    Raises:
        HTTPException: 400 if invalid category IDs provided
        HTTPException: 500 if database error occurs
    """
    try:
        # Validate category IDs
        if recipe.category_ids:
            categories = db.query(Category).filter(
                Category.id.in_(recipe.category_ids)
            ).all()

            if len(categories) != len(recipe.category_ids):
                found_ids = {c.id for c in categories}
                missing_ids = set(recipe.category_ids) - found_ids
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Categories with IDs {missing_ids} not found"
                )
        else:
            categories = []

        # Create recipe
        db_recipe = Recipe(
            title=recipe.title,
            description=recipe.description,
            instructions=recipe.instructions,
            prep_time=recipe.prep_time,
            cook_time=recipe.cook_time,
            servings=recipe.servings
        )

        # Add categories
        db_recipe.categories = categories

        # Add to session to get ID
        db.add(db_recipe)
        db.flush()  # Flush to get the recipe ID

        # Create ingredients
        for ingredient_data in recipe.ingredients:
            db_ingredient = Ingredient(
                recipe_id=db_recipe.id,
                name=ingredient_data.name,
                amount=ingredient_data.amount,
                unit=ingredient_data.unit
            )
            db.add(db_ingredient)

        # Commit transaction
        db.commit()
        db.refresh(db_recipe)

        return db_recipe

    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )


@router.put(
    "/{id}",
    response_model=RecipeDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a recipe",
    description="Update an existing recipe's information, ingredients, and categories.",
    responses={
        200: {"description": "Recipe updated successfully"},
        400: {"model": ErrorResponse, "description": "Invalid input data"},
        404: {"model": ErrorResponse, "description": "Recipe not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def update_recipe(
    id: int,
    recipe: RecipeUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing recipe.

    Args:
        id: Recipe ID
        recipe: Recipe data to update
        db: Database session

    Returns:
        RecipeDetailResponse: The updated recipe with all details

    Raises:
        HTTPException: 404 if recipe not found
        HTTPException: 400 if invalid category IDs provided
        HTTPException: 500 if database error occurs
    """
    try:
        # Get existing recipe
        db_recipe = db.query(Recipe).filter(Recipe.id == id).first()

        if not db_recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id {id} not found"
            )

        # Update basic fields
        update_data = recipe.model_dump(exclude_unset=True, exclude={"category_ids", "ingredients"})
        for field, value in update_data.items():
            setattr(db_recipe, field, value)

        # Update categories if provided
        if recipe.category_ids is not None:
            categories = db.query(Category).filter(
                Category.id.in_(recipe.category_ids)
            ).all()

            if len(categories) != len(recipe.category_ids):
                found_ids = {c.id for c in categories}
                missing_ids = set(recipe.category_ids) - found_ids
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Categories with IDs {missing_ids} not found"
                )

            db_recipe.categories = categories

        # Update ingredients if provided
        if recipe.ingredients is not None:
            # Delete existing ingredients
            db.query(Ingredient).filter(Ingredient.recipe_id == id).delete()

            # Add new ingredients
            for ingredient_data in recipe.ingredients:
                db_ingredient = Ingredient(
                    recipe_id=id,
                    name=ingredient_data.name,
                    amount=ingredient_data.amount,
                    unit=ingredient_data.unit
                )
                db.add(db_ingredient)

        # Commit transaction
        db.commit()
        db.refresh(db_recipe)

        return db_recipe

    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a recipe",
    description="Permanently delete a recipe and all its associated ingredients.",
    responses={
        204: {"description": "Recipe deleted successfully"},
        404: {"model": ErrorResponse, "description": "Recipe not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def delete_recipe(
    id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a recipe by ID.

    Args:
        id: Recipe ID
        db: Database session

    Returns:
        None (204 No Content)

    Raises:
        HTTPException: 404 if recipe not found
        HTTPException: 500 if database error occurs
    """
    try:
        # Get existing recipe
        db_recipe = db.query(Recipe).filter(Recipe.id == id).first()

        if not db_recipe:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipe with id {id} not found"
            )

        # Delete recipe (ingredients will be deleted via cascade)
        db.delete(db_recipe)
        db.commit()

        return None

    except HTTPException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )
