from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database.database import get_db
from app.services import text_service
from typing import Optional


router = APIRouter()

# Request model
class TextAnalysisRequest(BaseModel):
    text: str

# Response model
class TextAnalysisResponse(BaseModel):
    disaster_detected: bool
    disaster_type: Optional[str] = None
    severity_score: Optional[float] = None
    confidence_score: Optional[float] = None
    extracted_details: Optional[dict] = None
    temporal_info: Optional[dict] = None
    geographic_info: Optional[dict] = None
    analysis_id: int


@router.post("/analyze", response_model=TextAnalysisResponse)
def analyze_text(request: TextAnalysisRequest, db: Session = Depends(get_db)):
    """
    Analyze text input for disaster detection and information extraction
    """
    try:
        if not request.text or len(request.text.strip()) < 10:
            raise HTTPException(status_code=400, detail="Text must be at least 10 characters long")
        
        # Call text analysis service
        result = text_service.analyze_text(request.text, db)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/history")
def get_text_analysis_history(limit: int = 10, db: Session = Depends(get_db)):
    """
    Get history of text analyses
    """
    try:
        history = text_service.get_analysis_history(db, limit)
        return {"count": len(history), "analyses": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")