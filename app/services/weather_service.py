import httpx
from ..config import settings
from typing import Optional, Dict, Any

BASE_URL = 'http://api.weatherstack.com'

class WeatherService:
    async def get_coordinates(self, location: str) -> Optional[Dict[str, float]]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{BASE_URL}/current",
                    params={
                        "access_key": settings.WEATHERSTACK_API_KEY,
                        "query": location
                    },
                    timeout=10.0
                )
                data = response.json()
                
                if "location" in data:
                    return {
                        "lat": float(data["location"]["lat"]),
                        "lon": float(data["location"]["lon"])
                    }
                elif "error" in data:
                    print(f"Weatherstack API Error (get_coordinates): {data['error']}")
                
                return None
        except Exception as e:
            print(f"Error fetching coordinates for {location}: {e}")
            return None

    async def get_current_weather(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{BASE_URL}/current",
                    params={
                        "access_key": settings.WEATHERSTACK_API_KEY,
                        "query": f"{lat},{lon}",
                        # "units": "m" # Default is Metric (m), but good to be explicit if needed. 
                        # Docs say "unit" not "units", and default is "m".
                    },
                    timeout=10.0
                )
                data = response.json()
                
                if "current" in data:
                    current = data["current"]
                    return {
                        "temp": current.get("temperature"),
                        "humidity": current.get("humidity"),
                        "description": current.get("weather_descriptions", ["Unknown"])[0],
                        "windSpeed": current.get("wind_speed"),
                        "precipitation": current.get("precip", 0),
                        "icon": current.get("weather_icons", [""])[0]
                    }
                elif "error" in data:
                    print(f"Weatherstack API Error (get_current_weather): {data['error']}")
                    
                return None
        except Exception as e:
            print(f"Error fetching weather for {lat},{lon}: {e}")
            return None

    async def get_historical_context(self, lat: float, lon: float):
        # Simulated data as per original implementation
        return [
            { "date": "4 days ago", "temp": 28, "risk": "Low" },
            { "date": "3 days ago", "temp": 29, "risk": "Low" },
            { "date": "2 days ago", "temp": 30, "risk": "Moderate" },
            { "date": "Yesterday", "temp": 27, "risk": "Low" },
            { "date": "Today", "temp": 28, "risk": "Low" }
        ]

weather_service = WeatherService()
