from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List
from datetime import datetime
import uuid
import os

from ..database import supabase
from ..models import Assessment
from ..dependencies import get_current_user
from ..services.ai_service import analyze_hazard_risks
from ..utils.pdf_utils import generate_assessment_pdf

router = APIRouter(prefix="/api/assessments", tags=["Assessments"])

class AssessmentRequest(BaseModel):
    location: str
    propertyValue: float

@router.post("/")
async def create_assessment(
    data: AssessmentRequest,
    current_user = Depends(get_current_user)
):
    # Constants
    HAZARD_WEIGHTS = {
        "flood": 0.30,
        "storm": 0.25,
        "rainfall": 0.15,
        "heatwave": 0.10,
        "drought": 0.10,
        "wind": 0.10
    }

    EXPOSURE_WEIGHTS = {
        "propertyValue": 0.50,
        "occupancy": 0.30,
        "replacementCost": 0.20
    }

    MAX_PROPERTY_VALUE_BASELINE = 1_000_000.0

    # 1. AI Analysis (Hazard Probabilities)
    # Expected return: { "hazard_probabilities": { "flood": 0.X, ... }, "detailed_analysis": "..." }
    ai_result = await analyze_hazard_risks(data.location)
    
    hazard_probs = ai_result.get("hazard_probabilities", {})
    detailed_analysis = ai_result.get("detailed_analysis", "Analysis pending.")

    # 2. Calculate Hazard Score (Scaled 0-100)
    # Formula: sum(weight * prob) * 100
    raw_hazard_score = (
        (HAZARD_WEIGHTS["flood"] * hazard_probs.get("flood", 0)) +
        (HAZARD_WEIGHTS["storm"] * hazard_probs.get("storm", 0)) +
        (HAZARD_WEIGHTS["rainfall"] * hazard_probs.get("rainfall", 0)) +
        (HAZARD_WEIGHTS["heatwave"] * hazard_probs.get("heatwave", 0)) +
        (HAZARD_WEIGHTS["drought"] * hazard_probs.get("drought", 0)) +
        (HAZARD_WEIGHTS["wind"] * hazard_probs.get("wind", 0))
    )
    hazard_score = raw_hazard_score * 100

    # 3. Calculate Exposure Score (Scaled 0-100)
    # Property Value Scale
    property_value_scale = (data.propertyValue / MAX_PROPERTY_VALUE_BASELINE) * 10
    property_value_scale = max(0, min(100, property_value_scale)) # Clamp 0-100

    # Occupancy Risk (Static 50 as per Node.js logic)
    occupancy_risk_scale = 50.0

    # Replacement Cost Scale (80% of value)
    replacement_cost = data.propertyValue * 0.8
    replacement_cost_scale = (replacement_cost / MAX_PROPERTY_VALUE_BASELINE) * 10
    replacement_cost_scale = max(0, min(100, replacement_cost_scale))

    exposure_score = (
        (EXPOSURE_WEIGHTS["propertyValue"] * property_value_scale) +
        (EXPOSURE_WEIGHTS["occupancy"] * occupancy_risk_scale) +
        (EXPOSURE_WEIGHTS["replacementCost"] * replacement_cost_scale)
    )

    # 4. Total Weighted Risk Score
    # 70% Hazard, 30% Exposure
    weighted_risk_score = (hazard_score * 0.70) + (exposure_score * 0.30)

    new_assessment_data = {
        "id": str(uuid.uuid4()),
        "userId": current_user.id,
        "location": data.location,
        "propertyValue": data.propertyValue,
        "riskScore": round(weighted_risk_score, 2),
        "hazardScore": round(hazard_score, 2),
        "exposureScore": round(exposure_score, 2),
        "aiAnalysis": detailed_analysis,
        "createdAt": datetime.utcnow().isoformat()
    }
    
    insert_response = supabase.table("Assessment").insert(new_assessment_data).execute()
    
    if not insert_response.data:
        raise HTTPException(status_code=500, detail="Failed to save assessment")
        
    return insert_response.data[0]

@router.get("/", response_model=List[dict]) 
async def get_assessments(
    current_user = Depends(get_current_user)
):
    response = supabase.table("Assessment").select("*").eq("userId", current_user.id).execute()
    return response.data

@router.get("/{assessment_id}/pdf")
async def download_assessment_pdf(
    assessment_id: str,
    current_user = Depends(get_current_user)
):
    # Fetch assessment
    response = supabase.table("Assessment").select("*").eq("id", assessment_id).eq("userId", current_user.id).execute()
    
    if not response.data or len(response.data) == 0:
        raise HTTPException(status_code=404, detail="Assessment not found")
    
    assessment = response.data[0]
    
    # Generate PDF
    try:
        pdf_path = generate_assessment_pdf(assessment)
        
        # Cleanup is tricky with FileResponse. 
        # Ideally use BackgroundTasks to delete after sending.
        # For now, let's just return it. OS handles temp files eventually or we assume low volume.
        return FileResponse(
            pdf_path, 
            media_type='application/pdf', 
            filename=f"Assessment_{assessment_id}.pdf"
        )
    except Exception as e:
        print(f"PDF Generation Error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate PDF")
