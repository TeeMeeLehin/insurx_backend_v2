from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from ..database import supabase
from ..models import User
from ..dependencies import get_current_user

router = APIRouter(prefix="/api/user", tags=["User"])

@router.get("/dashboard")
async def get_user_dashboard(
    current_user: User = Depends(get_current_user)
):
    """
     aggregatres User Info, Recent Assessments, and Monitoring Area data.
    """
    
    # 1. Fetch Assessments (Recent 5)
    # Supabase Python client syntax for ordering and limiting
    assessments_response = supabase.table("Assessment").select("*").eq("userId", current_user.id).order("createdAt", desc=True).limit(5).execute()
    assessments = assessments_response.data if assessments_response.data else []

    # 2. Fetch Monitoring Area
    monitoring_response = supabase.table("MonitoringArea").select("*").eq("userId", current_user.id).execute()
    monitoring_area = monitoring_response.data[0] if monitoring_response.data else None

    # 3. Construct Response
    return {
        "user": {
            "id": current_user.id,
            "fullName": current_user.fullName,
            "email": current_user.email,
            "subscriptionStatus": current_user.subscriptionStatus,
            "plan": current_user.plan
        },
        "assessments": assessments,
        "monitoringArea": monitoring_area
    }
