from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime

# User Schemas
class UserBase(BaseModel):
    age: int
    weight: float
    height: float
    gender: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    metabolic_factors: Dict
    class Config:
        from_attributes = True

# Intake Schemas
class IntakeBase(BaseModel):
    food_type: str
    nutrients: Dict[str, float] = {}
    image_url: Optional[str] = None

class IntakeCreate(IntakeBase):
    user_id: int

class IntakeUpdate(BaseModel):
    food_type: Optional[str] = None
    nutrients: Optional[Dict[str, float]] = None

class IntakeLog(IntakeBase):
    id: int
    user_id: int
    timestamp: datetime
    class Config:
        from_attributes = True

# Water Quick Add Schema
class WaterQuickAdd(BaseModel):
    user_id: int
    amount_ml: int

# Excretion Schemas
class ExcretionBase(BaseModel):
    type: str
    urgency: str
    volume: str
    duration_seconds: Optional[int] = None

class ExcretionCreate(ExcretionBase):
    user_id: int

class ExcretionLog(ExcretionBase):
    id: int
    user_id: int
    timestamp: datetime
    class Config:
        from_attributes = True

# Weight Schemas
class WeightBase(BaseModel):
    weight: float

class WeightCreate(WeightBase):
    user_id: int

class WeightLog(WeightBase):
    id: int
    user_id: int
    timestamp: datetime
    class Config:
        from_attributes = True

# Advanced Feature Schemas
class CalibrationStatus(BaseModel):
    status: str # "learning", "calibrated"
    data_points: int
    completion_percentage: int

class DailyReport(BaseModel):
    date: str
    total_water_ml: float
    total_fiber_g: float
    excretion_count: int
    avg_urgency: str

class PredictionResponse(BaseModel):
    predicted_time: datetime
    confidence: float
    type: str # "urination", "defecation"
    message: str
