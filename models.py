from sqlalchemy import Column, Integer, String, Float, JSON, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    age = Column(Integer)
    weight = Column(Float) # kg
    height = Column(Float) # cm
    gender = Column(String) # male/female
    metabolic_factors = Column(JSON, default={}) # Stores personal calibration data
    
    intake_logs = relationship("IntakeLog", back_populates="user")
    excretion_logs = relationship("ExcretionLog", back_populates="user")
    weight_logs = relationship("WeightLog", back_populates="user")

class IntakeLog(Base):
    __tablename__ = "intake_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    image_url = Column(String, nullable=True)
    food_type = Column(String) # Result of AI analysis (e.g., "Apple", "Coffee")
    nutrients = Column(JSON) # {"fiber_g": 4.0, "water_ml": 100, "caffeine_mg": 0}
    
    user = relationship("User", back_populates="intake_logs")

class ExcretionLog(Base):
    __tablename__ = "excretion_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    type = Column(String) # "urine", "defecation"
    urgency = Column(String) # "low", "medium", "high", "emergency"
    volume = Column(String) # "small", "medium", "large"
    duration_seconds = Column(Integer, nullable=True)
    
    user = relationship("User", back_populates="excretion_logs")

class WeightLog(Base):
    __tablename__ = "weight_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    weight = Column(Float) # kg
    
    user = relationship("User", back_populates="weight_logs")
