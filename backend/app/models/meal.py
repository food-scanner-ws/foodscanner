from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, ForeignKey, Date, Enum as SQLEnum
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.orm import relationship
import enum

class MealType(str, enum.Enum):
    breakfast = "breakfast"
    lunch = "lunch"
    dinner = "dinner"
    snack = "snack"

class Meal(Base):
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    meal_type = Column(SQLEnum(MealType), nullable=False)
    date = Column(Date, nullable=False)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="meals")
    items = relationship("MealItem", back_populates="meal", cascade="all, delete-orphan")

class MealItem(Base):
    __tablename__ = "meal_items"

    id = Column(Integer, primary_key=True, index=True)
    meal_id = Column(Integer, ForeignKey("meals.id"), nullable=False)
    food_id = Column(Integer, ForeignKey("foods.id"), nullable=True) # can be null if custom unlinked food
    food_name = Column(String, nullable=False)
    quantity_g = Column(Float, nullable=False)
    quantity_display = Column(String, nullable=True)
    quantity_unit = Column(String, nullable=True, default="g")
    
    calories = Column(Float, default=0)
    protein = Column(Float, default=0)
    carbs = Column(Float, default=0)
    fat = Column(Float, default=0)
    
    confidence = Column(Float, nullable=True)
    is_estimate = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    meal = relationship("Meal", back_populates="items")
    food = relationship("Food", back_populates="meal_items")
