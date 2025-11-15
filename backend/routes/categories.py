"""
API routes for category management.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from database import get_db
from models import Category
from schemas import CategoryCreate, CategoryResponse, ErrorResponse

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get(
    "",
    response_model=List[CategoryResponse],
    status_code=status.HTTP_200_OK,
    summary="List all categories",
    description="Retrieve a list of all available recipe categories."
)
async def list_categories(db: Session = Depends(get_db)):
    """
    Get all categories from the database.

    Returns:
        List[CategoryResponse]: List of all categories
    """
    try:
        categories = db.query(Category).order_by(Category.name).all()
        return categories
    except SQLAlchemyError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error occurred: {str(e)}"
        )


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new category",
    description="Create a new recipe category with a unique name.",
    responses={
        201: {"description": "Category created successfully"},
        400: {
            "model": ErrorResponse,
            "description": "Invalid input or category already exists"
        },
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new category.

    Args:
        category: Category data to create
        db: Database session

    Returns:
        CategoryResponse: The created category

    Raises:
        HTTPException: 400 if category name already exists
        HTTPException: 500 if database error occurs
    """
    try:
        # Check if category with same name already exists
        existing_category = db.query(Category).filter(
            Category.name == category.name
        ).first()

        if existing_category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with name '{category.name}' already exists"
            )

        # Create new category
        db_category = Category(
            name=category.name,
            description=category.description
        )

        db.add(db_category)
        db.commit()
        db.refresh(db_category)

        return db_category

    except HTTPException:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{category.name}' already exists"
        )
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
