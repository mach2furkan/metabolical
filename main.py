from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict
from datetime import datetime, timedelta
import random

import models, schemas, database

# Create tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Metabolic Analysis API", description="Backend for Metabolic Analysis & Prediction App")

# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"status": "active", "message": "Metabolic Brain is running... V2 Features Active."}

# User Endpoints
@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = models.User(
        age=user.age, 
        weight=user.weight, 
        height=user.height, 
        gender=user.gender,
        metabolic_factors={} # Initialize empty
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/{user_id}", response_model=schemas.User)
def read_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

# --- 1. Mock AI Görüntü Analizi ---
@app.post("/ai/analyze", response_model=schemas.IntakeBase)
def analyze_image(image_url: str):
    """
    Mock AI Service. Returns random food and nutrient data for testing.
    """
    foods = [
        {"name": "Mercimek Çorbası", "fiber": 4.5, "water": 200},
        {"name": "Izgara Tavuk & Pilav", "fiber": 2.0, "water": 100},
        {"name": "Yeşil Elma", "fiber": 3.0, "water": 80},
        {"name": "Latte", "fiber": 0, "water": 250},
    ]
    selection = random.choice(foods)
    return {
        "food_type": selection["name"],
        "nutrients": {"fiber_g": selection["fiber"], "water_ml": selection["water"]},
        "image_url": image_url
    }

# --- 2. Hızlı Su Ekleme ---
@app.post("/intake/water", response_model=schemas.IntakeLog)
def add_water(quick_add: schemas.WaterQuickAdd, db: Session = Depends(get_db)):
    db_intake = models.IntakeLog(
        user_id=quick_add.user_id,
        food_type="Water",
        nutrients={"water_ml": quick_add.amount_ml, "fiber_g": 0},
        image_url=None
    )
    db.add(db_intake)
    db.commit()
    db.refresh(db_intake)
    return db_intake

# --- 3. Kural Tabanlı Tahmin Motoru ---
@app.get("/predict/next-visit", response_model=schemas.PredictionResponse)
def predict_next_visit(user_id: int, db: Session = Depends(get_db)):
    # Simple Rule: Last water intake + 90 mins
    last_intake = db.query(models.IntakeLog).filter(
        models.IntakeLog.user_id == user_id
    ).order_by(models.IntakeLog.timestamp.desc()).first()
    
    if not last_intake:
        return {
            "predicted_time": datetime.utcnow() + timedelta(minutes=60),
            "confidence": 0.3,
            "type": "urination",
            "message": "Yeterli veri yok, varsayılan tahmin."
        }
    
    # Mock logic
    predicted_time = last_intake.timestamp + timedelta(minutes=90)
    return {
        "predicted_time": predicted_time,
        "confidence": 0.75,
        "type": "urination",
        "message": "Son su alımına göre tahmin."
    }

# --- 4. Günlük Özet Raporu ---
@app.get("/reports/daily/{date}", response_model=schemas.DailyReport)
def get_daily_report(date: str, user_id: int, db: Session = Depends(get_db)):
    # Date format: YYYY-MM-DD (Mock implementation uses current day)
    start_of_day = datetime.utcnow().replace(hour=0, minute=0, second=0)
    
    intakes = db.query(models.IntakeLog).filter(
        models.IntakeLog.user_id == user_id,
        models.IntakeLog.timestamp >= start_of_day
    ).all()
    
    total_water = sum([i.nutrients.get("water_ml", 0) for i in intakes if i.nutrients])
    total_fiber = sum([i.nutrients.get("fiber_g", 0) for i in intakes if i.nutrients])
    
    excretions = db.query(models.ExcretionLog).filter(
        models.ExcretionLog.user_id == user_id,
        models.ExcretionLog.timestamp >= start_of_day
    ).count()

    return {
        "date": date,
        "total_water_ml": total_water,
        "total_fiber_g": total_fiber,
        "excretion_count": excretions,
        "avg_urgency": "medium" # Placeholder
    }

# --- 5. Kilo Takibi ---
@app.post("/tracking/weight", response_model=schemas.WeightLog)
def add_weight_log(weight: schemas.WeightCreate, db: Session = Depends(get_db)):
    db_weight = models.WeightLog(**weight.dict())
    db.add(db_weight)
    db.commit()
    db.refresh(db_weight)
    return db_weight

# --- 6. Kayıt Güncelleme ---
@app.patch("/intake/{log_id}", response_model=schemas.IntakeLog)
def update_intake_log(log_id: int, intake_update: schemas.IntakeUpdate, db: Session = Depends(get_db)):
    db_intake = db.query(models.IntakeLog).filter(models.IntakeLog.id == log_id).first()
    if not db_intake:
        raise HTTPException(status_code=404, detail="Log not found")
    
    if intake_update.food_type:
        db_intake.food_type = intake_update.food_type
    if intake_update.nutrients:
        db_intake.nutrients = intake_update.nutrients
        
    db.commit()
    db.refresh(db_intake)
    return db_intake

# --- 7. Kayıt Silme ---
@app.delete("/intake/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_intake_log(log_id: int, db: Session = Depends(get_db)):
    db_intake = db.query(models.IntakeLog).filter(models.IntakeLog.id == log_id).first()
    if not db_intake:
        raise HTTPException(status_code=404, detail="Log not found")
    db.delete(db_intake)
    db.commit()
    return None

# --- 8. Kalibrasyon Durumu ---
@app.get("/users/{user_id}/calibration", response_model=schemas.CalibrationStatus)
def get_calibration_status(user_id: int, db: Session = Depends(get_db)):
    log_count = db.query(models.ExcretionLog).filter(models.ExcretionLog.user_id == user_id).count()
    status = "learning"
    percentage = min(100, (log_count / 50) * 100) # Assuming 50 logs needed
    
    if log_count > 50:
        status = "calibrated"
        
    return {
        "status": status,
        "data_points": log_count,
        "completion_percentage": int(percentage)
    }

# --- 9. Veri Dışa Aktarma (Export) ---
@app.get("/users/{user_id}/export")
def export_user_data(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    intakes = db.query(models.IntakeLog).filter(models.IntakeLog.user_id == user_id).all()
    excretions = db.query(models.ExcretionLog).filter(models.ExcretionLog.user_id == user_id).all()
    
    return {
        "user_profile": user,
        "intake_history": intakes,
        "excretion_history": excretions
    }

# --- 10. Gelişmiş Sağlık Kontrolü ---
@app.get("/health/db")
def health_check_db(db: Session = Depends(get_db)):
    try:
        # Execute a simple query
        db.execute(func.now())
        return {"database": "connected", "api": "active"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

# Standard Endpoints (Existing)
@app.post("/intake/", response_model=schemas.IntakeLog)
def create_intake_log(intake: schemas.IntakeCreate, db: Session = Depends(get_db)):
    db_intake = models.IntakeLog(**intake.dict())
    db.add(db_intake)
    db.commit()
    db.refresh(db_intake)
    return db_intake

@app.get("/users/{user_id}/intake/", response_model=List[schemas.IntakeLog])
def read_intake_logs(user_id: int, db: Session = Depends(get_db)):
    return db.query(models.IntakeLog).filter(models.IntakeLog.user_id == user_id).all()

@app.post("/excretion/", response_model=schemas.ExcretionLog)
def create_excretion_log(excretion: schemas.ExcretionCreate, db: Session = Depends(get_db)):
    db_excretion = models.ExcretionLog(**excretion.dict())
    db.add(db_excretion)
    db.commit()
    db.refresh(db_excretion)
    return db_excretion
