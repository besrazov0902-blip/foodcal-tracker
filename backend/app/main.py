from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import os
import shutil

from . import models
from .database import engine, SessionLocal
from .ml.classifier import predict as classify_image
from .services.calories import get_calories

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="FoodCal Tracker")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/scan")
async def scan_food(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    try:
        predictions = classify_image(file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка распознавания: {str(e)}")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

    result = []
    for pred in predictions:
        calories_info = get_calories(pred["name"])
        result.append({
            "name": pred["name"],
            "confidence": pred["confidence"],
            "calories_per_100g": calories_info["calories_per_100g"] if calories_info else None,
            "source": calories_info["source"] if calories_info else "unknown"
        })
    return {"predictions": result}

@app.post("/log")
async def save_log(entry: dict, db: Session = Depends(get_db)):
    if not all(k in entry for k in ("user_id", "food_name", "calories")):
        raise HTTPException(status_code=422, detail="Отсутствуют обязательные поля")
    log_entry = models.FoodLog(
        user_id=entry["user_id"],
        food_name=entry["food_name"],
        calories=float(entry["calories"]),
        image_base64=entry.get("image_base64"),
        created_at=datetime.utcnow()
    )
    db.add(log_entry)
    db.commit()
    db.refresh(log_entry)
    return {"id": log_entry.id, "created_at": log_entry.created_at.isoformat()}

@app.get("/history")
async def get_history(user_id: int = 1, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    logs = db.query(models.FoodLog)\
             .filter(models.FoodLog.user_id == user_id)\
             .order_by(models.FoodLog.created_at.desc())\
             .offset(skip).limit(limit).all()
    return [{
        "id": log.id,
        "food_name": log.food_name,
        "calories": log.calories,
        "created_at": log.created_at.isoformat(),
        "image_base64": log.image_base64
    } for log in logs]

@app.delete("/log/{log_id}")
async def delete_log(log_id: int, db: Session = Depends(get_db)):
    log_entry = db.query(models.FoodLog).filter(models.FoodLog.id == log_id).first()
    if not log_entry:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    db.delete(log_entry)
    db.commit()
    return {"detail": "Запись удалена"}