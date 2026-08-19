from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy.orm import relationship
import enum

class ActivityLevel(str, enum.Enum):
    sedentary = "sedentary"
    light = "light"
    moderate = "moderate"
    active = "active"
    very_active = "very_active"

class Goal(str, enum.Enum):
    maintain = "maintain"
    gain = "gain"
    lose = "lose"

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    daily_calorie_target = Column(Integer, default=2500)
    daily_protein_target = Column(Integer, default=120)
    body_weight_kg = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)
    age = Column(Integer, nullable=True)
    activity_level = Column(SQLEnum(ActivityLevel), default=ActivityLevel.sedentary)
    goal = Column(SQLEnum(Goal), default=Goal.maintain)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="profile")
