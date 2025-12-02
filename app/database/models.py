from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.database import Base

# Main analysis table
class DisasterAnalysis(Base):
    __tablename__ = "disaster_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    input_type = Column(String(10))  # 'text' or 'image'
    input_content = Column(Text, nullable=True)  # For text input
    image_path = Column(String(500), nullable=True)  # For image input
    disaster_detected = Column(Boolean, default=False)
    disaster_type = Column(String(50), nullable=True)  # Earthquake, Flood, etc.
    severity_score = Column(Float, nullable=True)  # 0-100
    severity_category = Column(String(20), nullable=True)  # Low, Medium, High, Catastrophic
    confidence_score = Column(Float, nullable=True)  # Model confidence
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    text_extraction = relationship("TextExtraction", back_populates="analysis", uselist=False)
    temporal_info = relationship("TemporalInfo", back_populates="analysis", uselist=False)
    geographic_info = relationship("GeographicInfo", back_populates="analysis", uselist=False)
    image_detections = relationship("ImageDetection", back_populates="analysis")


# Text extraction details
class TextExtraction(Base):
    __tablename__ = "text_extractions"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("disaster_analyses.id"), unique=True)
    deaths = Column(String(100), nullable=True)
    injuries = Column(String(100), nullable=True)
    missing_persons = Column(String(100), nullable=True)
    buildings_collapsed = Column(String(100), nullable=True)
    roads_damaged = Column(String(100), nullable=True)
    financial_loss = Column(String(200), nullable=True)
    other_damages = Column(Text, nullable=True)
    
    # Relationship
    analysis = relationship("DisasterAnalysis", back_populates="text_extraction")


# Temporal information
class TemporalInfo(Base):
    __tablename__ = "temporal_info"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("disaster_analyses.id"), unique=True)
    day = Column(String(20), nullable=True)
    date = Column(Integer, nullable=True)
    month = Column(String(20), nullable=True)
    year = Column(Integer, nullable=True)
    hour = Column(Integer, nullable=True)
    am_pm = Column(String(10), nullable=True)
    raw_temporal_text = Column(String(200), nullable=True)
    
    # Relationship
    analysis = relationship("DisasterAnalysis", back_populates="temporal_info")


# Geographic information
class GeographicInfo(Base):
    __tablename__ = "geographic_info"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("disaster_analyses.id"), unique=True)
    city = Column(String(100), nullable=True)
    region = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    accuracy = Column(String(20), nullable=True)  # High, Medium, Low
    
    # Relationship
    analysis = relationship("DisasterAnalysis", back_populates="geographic_info")


# Image detection details (YOLO results)
class ImageDetection(Base):
    __tablename__ = "image_detections"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("disaster_analyses.id"))
    object_type = Column(String(100))  # collapsed_building, crack, fire, etc.
    confidence = Column(Float)  # Detection confidence
    bounding_box = Column(JSON)  # {x1, y1, x2, y2}
    count = Column(Integer, default=1)
    
    # Relationship
    analysis = relationship("DisasterAnalysis", back_populates="image_detections")