from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)

class FoodLog(Base):
    __tablename__ = "food_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    food_name = Column(String, nullable=False)
    calories = Column(Float, nullable=False)          # ккал на порцию/100 г, как решите
    image_base64 = Column(Text, nullable=True)        # base64-строка миниатюры
    created_at = Column(DateTime, default=datetime.utcnow)