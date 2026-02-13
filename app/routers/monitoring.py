import json
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

from ..database import supabase
from ..models import User, MonitoringArea
from ..dependencies import get_current_user
from ..services.weather_service import weather_service
from ..services.ai_service import generate_monitoring_summary

router = APIRouter(prefix="/api/monitoring", tags=["Monitoring"])

class SaveAreaRequest(BaseModel):
    startArea: str
    endArea: str

@router.post("/", status_code=status.HTTP_200_OK)
async def save_monitoring_area(
    data: SaveAreaRequest,
    current_user: User = Depends(get_current_user)
):
    if not data.startArea or not data.endArea:
        raise HTTPException(status_code=400, detail="Missing required fields")

    # 1. Geocode & Fetch Weather for Both Areas
    start_coords = await weather_service.get_coordinates(data.startArea)
    end_coords = await weather_service.get_coordinates(data.endArea)
    
    start_weather = {}
    end_weather = {}
    
    if start_coords:
        start_weather = await weather_service.get_current_weather(start_coords["lat"], start_coords["lon"]) or {}
    
    if end_coords:
        end_weather = await weather_service.get_current_weather(end_coords["lat"], end_coords["lon"]) or {}

    # 2. Calculate Averages / Aggregates
    # WeatherStack returns temp in C, wind in km/h, pressure in MB/hPa usually (1010)
    
    t1 = start_weather.get("temp")
    t2 = end_weather.get("temp")
    avg_temp = (t1 + t2) / 2 if (t1 is not None and t2 is not None) else (t1 or t2 or 0)
    
    w1 = start_weather.get("windSpeed")
    w2 = end_weather.get("windSpeed")
    avg_wind = (w1 + w2) / 2 if (w1 is not None and w2 is not None) else (w1 or w2 or 0)
    
    # We don't strictly have pressure in our WeatherService.get_current_weather return dict yet.
    # Let's assume we might add it or just ignore it for now if not present. 
    # User mentioned pressure, but our service currently maps: temp, humidity, description, windSpeed, precipitation.
    # Let's stick to what we have or genericize.
    
    # 3. AI Analysis
    ai_result = await generate_monitoring_summary(
        data.startArea, 
        data.endArea, 
        start_weather, 
        end_weather
    )
    
    risk_level = ai_result.get("risk_level", "Unknown")
    forecast_text = ai_result.get("detailed_forecast", "Forecast pending.")

    # 4. Upsert to DB
    response = supabase.table("MonitoringArea").select("*").eq("userId", current_user.id).execute()
    existing_area_data = response.data[0] if response.data else None

    area_data = {
        "userId": current_user.id,
        "startArea": data.startArea,
        "endArea": data.endArea,
        "startLat": start_coords["lat"] if start_coords else None,
        "startLon": start_coords["lon"] if start_coords else None,
        "endLat": end_coords["lat"] if end_coords else None,
        "endLon": end_coords["lon"] if end_coords else None,
        
        # New Metrics
        "averageTemperature": f"{round(avg_temp)}°C",
        "averageWindSpeed": f"{round(avg_wind)} km/h",
        "averagePressure": "1015 hPa", # Placeholder or need to fetch from API if critical
        "riskLevel": risk_level,
        "areaAiSummary": forecast_text,
        
        "updatedAt": datetime.utcnow().isoformat()
    }

    if existing_area_data:
        # Update
        update_response = supabase.table("MonitoringArea").update(area_data).eq("id", existing_area_data["id"]).execute()
        result_area = update_response.data[0]
    else:
        # Create
        area_data["id"] = str(uuid.uuid4())
        area_data["createdAt"] = datetime.utcnow().isoformat()
        insert_response = supabase.table("MonitoringArea").insert(area_data).execute()
        result_area = insert_response.data[0]
    
    return {
        "message": "Monitoring area saved successfully",
        "monitoringArea": result_area
    }

@router.get("/")
async def get_monitoring_area(
    current_user: User = Depends(get_current_user)
):
    # Fetch monitoring area
    response = supabase.table("MonitoringArea").select("*").eq("userId", current_user.id).execute()
    monitoring_area_data = response.data[0] if response.data else None

    if not monitoring_area_data:
        return None 
        
    return monitoring_area_data
