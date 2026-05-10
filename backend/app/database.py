# app/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Используем SQLite – файл foodcal.db будет создан в той же папке
DATABASE_URL = "sqlite:///./foodcal.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)