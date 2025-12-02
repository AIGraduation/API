from sqlalchemy.orm import Session
from fastapi import UploadFile
from app.database.models import DisasterAnalysis, ImageDetection, GeographicInfo
from app.ml_models import image_classifier, object_detector, image_severity_estimator, image_geo_extractor
import os
import uuid
from datetime import datetime

async def analyze_image(file: UploadFile, contents: bytes, db: Session):
    """
    Main function to analyze image input
    """
    # Save uploaded image
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(upload_dir, unique_filename)
    
    # Save file
    with open(file_path, "wb") as f:
        f.write(contents)
    
    # Step 1: Binary classification - is this a disaster image?
    is_disaster, confidence = image_classifier.is_disaster_image(file_path)
    
    if not is_disaster:
        # Save analysis with no disaster detected
        analysis = DisasterAnalysis(
            input_type="image",
            image_path=file_path,
            disaster_detected=False,
            confidence_score=confidence
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
        return {
            "disaster_detected": False,
            "confidence_score": confidence,
            "analysis_id": analysis.id,
            "image_url": f"/uploads/{unique_filename}",
            "disaster_type": None,
            "severity_score": None,
            "severity_category": None,
            "detections": [],
            "geographic_info": None
        }
    
    # Step 2: Multi-class classification - what type of disaster?
    disaster_type, type_confidence = image_classifier.classify_disaster_type(file_path)
    
    # Step 3: Object detection with YOLO
    detections = object_detector.detect_objects(file_path)
    
    # Step 4: Severity estimation
    severity_score, severity_category = image_severity_estimator.estimate_severity(
        file_path, disaster_type, detections
    )
    
    # Step 5: Geographic extraction (EXIF + visual)
    geo_data = image_geo_extractor.extract_location(file_path)
    
    # Save to database
    analysis = DisasterAnalysis(
        input_type="image",
        image_path=file_path,
        disaster_detected=True,
        disaster_type=disaster_type,
        severity_score=severity_score,
        severity_category=severity_category,
        confidence_score=type_confidence
    )
    db.add(analysis)
    db.flush()
    
    # Save detections
    for detection in detections:
        img_detect = ImageDetection(
            analysis_id=analysis.id,
            object_type=detection["class"],
            confidence=detection["confidence"],
            bounding_box=detection["bbox"],
            count=1
        )
        db.add(img_detect)
    
    # Save geographic info if available
    if geo_data:
        geo = GeographicInfo(
            analysis_id=analysis.id,
            city=geo_data.get("city"),
            region=geo_data.get("region"),
            country=geo_data.get("country"),
            latitude=geo_data.get("latitude"),
            longitude=geo_data.get("longitude"),
            accuracy=geo_data.get("accuracy")
        )
        db.add(geo)
    
    db.commit()
    db.refresh(analysis)
    
    return {
        "disaster_detected": True,
        "disaster_type": disaster_type,
        "severity_score": severity_score,
        "severity_category": severity_category,
        "confidence_score": type_confidence,
        "detections": detections,
        "geographic_info": geo_data,
        "analysis_id": analysis.id,
        "image_url": f"/uploads/{unique_filename}"
    }


def get_analysis_history(db: Session, limit: int = 10):
    """
    Get history of image analyses
    """
    analyses = db.query(DisasterAnalysis).filter(
        DisasterAnalysis.input_type == "image"
    ).order_by(DisasterAnalysis.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": a.id,
            "image_url": f"/{a.image_path}",
            "disaster_detected": a.disaster_detected,
            "disaster_type": a.disaster_type,
            "severity_score": a.severity_score,
            "severity_category": a.severity_category,
            "created_at": a.created_at.isoformat()
        }
        for a in analyses
    ]