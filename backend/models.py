"""
Database models for the Recipe Manager application.

This module defines the SQLAlchemy ORM models for recipes, categories, and ingredients.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


# Association table for many-to-many relationship between Recipe and Category
recipe_category = Table(
    'recipe_category',
    Base.metadata,
    Column('recipe_id', Integer, ForeignKey('recipes.id', ondelete='CASCADE'), primary_key=True),
    Column('category_id', Integer, ForeignKey('categories.id', ondelete='CASCADE'), primary_key=True)
)


class Recipe(Base):
    """
    Recipe model representing a cooking recipe.

    Attributes:
        id: Primary key
        title: Recipe title
        description: Short description of the recipe
        instructions: Detailed cooking instructions
        prep_time: Preparation time in minutes
        cook_time: Cooking time in minutes
        servings: Number of servings the recipe yields
        created_at: Timestamp when recipe was created
        updated_at: Timestamp when recipe was last updated
        ingredients: Relationship to Ingredient model
        categories: Relationship to Category model (many-to-many)
    """
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    instructions = Column(Text, nullable=False)
    prep_time = Column(Integer, nullable=True, comment="Preparation time in minutes")
    cook_time = Column(Integer, nullable=True, comment="Cooking time in minutes")
    servings = Column(Integer, nullable=True, comment="Number of servings")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    ingredients = relationship(
        "Ingredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        lazy="joined"
    )
    categories = relationship(
        "Category",
        secondary=recipe_category,
        back_populates="recipes",
        lazy="joined"
    )

    def __repr__(self):
        return f"<Recipe(id={self.id}, title='{self.title}')>"


class Category(Base):
    """
    Category model for organizing recipes.

    Attributes:
        id: Primary key
        name: Category name (e.g., "Desserts", "Main Course")
        description: Description of the category
        recipes: Relationship to Recipe model (many-to-many)
    """
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)

    # Relationships
    recipes = relationship(
        "Recipe",
        secondary=recipe_category,
        back_populates="categories"
    )

    def __repr__(self):
        return f"<Category(id={self.id}, name='{self.name}')>"


class Ingredient(Base):
    """
    Ingredient model representing an ingredient in a recipe.

    Attributes:
        id: Primary key
        recipe_id: Foreign key to Recipe
        name: Ingredient name (e.g., "flour", "sugar")
        amount: Quantity of the ingredient (e.g., "2", "1.5")
        unit: Unit of measurement (e.g., "cups", "tablespoons", "grams")
        recipe: Relationship to Recipe model
    """
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    amount = Column(String(50), nullable=True)
    unit = Column(String(50), nullable=True)

    # Relationships
    recipe = relationship("Recipe", back_populates="ingredients")

    def __repr__(self):
        return f"<Ingredient(id={self.id}, name='{self.name}', amount='{self.amount}', unit='{self.unit}')>"
