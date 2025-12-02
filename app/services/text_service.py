from sqlalchemy.orm import Session
from app.database.models import DisasterAnalysis, TextExtraction, TemporalInfo, GeographicInfo
from app.ml_models import text_classifier, severity_estimator, info_extractor, temporal_extractor, geo_extractor

def analyze_text(text: str, db: Session):
    """
    Main function to analyze text input
    """
    # Step 1: Binary classification - is this about a disaster?
    is_disaster, confidence = text_classifier.is_disaster(text)
    
    if not is_disaster:
        # Save analysis with no disaster detected
        analysis = DisasterAnalysis(
            input_type="text",
            input_content=text,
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
            "disaster_type": None,
            "severity_score": None,
            "extracted_details": None,
            "temporal_info": None,
            "geographic_info": None
        }
    
    # Step 2: Multi-class classification - what type of disaster?
    disaster_type, type_confidence = text_classifier.classify_disaster_type(text)
    
    # Step 3: Severity estimation
    severity_score = severity_estimator.estimate_text_severity(text, disaster_type)
    
    # Step 4: Information extraction
    extracted_info = info_extractor.extract_damage_info(text)
    
    # Step 5: Temporal extraction
    temporal_data = temporal_extractor.extract_temporal_info(text)
    
    # Step 6: Geographic extraction
    geo_data = geo_extractor.extract_geographic_info(text)
    
    # Save to database
    analysis = DisasterAnalysis(
        input_type="text",
        input_content=text,
        disaster_detected=True,
        disaster_type=disaster_type,
        severity_score=severity_score,
        confidence_score=type_confidence
    )
    db.add(analysis)
    db.flush()
    
    # Save text extraction
    text_ext = TextExtraction(
        analysis_id=analysis.id,
        deaths=extracted_info.get("deaths"),
        injuries=extracted_info.get("injuries"),
        missing_persons=extracted_info.get("missing_persons"),
        buildings_collapsed=extracted_info.get("buildings_collapsed"),
        roads_damaged=extracted_info.get("roads_damaged"),
        financial_loss=extracted_info.get("financial_loss"),
        other_damages=extracted_info.get("other_damages")
    )
    db.add(text_ext)
    
    # Save temporal info
    temporal = TemporalInfo(
        analysis_id=analysis.id,
        day=temporal_data.get("day"),
        date=temporal_data.get("date"),
        month=temporal_data.get("month"),
        year=temporal_data.get("year"),
        hour=temporal_data.get("hour"),
        am_pm=temporal_data.get("am_pm"),
        raw_temporal_text=temporal_data.get("raw_text")
    )
    db.add(temporal)
    
    # Save geographic info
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
        "confidence_score": type_confidence,
        "extracted_details": extracted_info,
        "temporal_info": temporal_data,
        "geographic_info": geo_data,
        "analysis_id": analysis.id
    }


def get_analysis_history(db: Session, limit: int = 10):
    """
    Get history of text analyses
    """
    analyses = db.query(DisasterAnalysis).filter(
        DisasterAnalysis.input_type == "text"
    ).order_by(DisasterAnalysis.created_at.desc()).limit(limit).all()
    
    return [
        {
            "id": a.id,
            "text": a.input_content[:100] + "..." if len(a.input_content) > 100 else a.input_content,
            "disaster_detected": a.disaster_detected,
            "disaster_type": a.disaster_type,
            "severity_score": a.severity_score,
            "created_at": a.created_at.isoformat()
        }
        for a in analyses
    ]