import json
from google import genai
from google.genai import types
from openai import AsyncOpenAI
from ..config import settings

client = genai.Client(api_key=settings.GEMINI_API_KEY)
openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

MODEL_NAME = "gemini-2.0-flash"
OPENAI_MODEL_NAME = "gpt-4o" # or gpt-3.5-turbo

async def generate_risk_analysis(area_name: str, weather_context: dict) -> str:
    print(f"[AI Service] Generating risk analysis for: {area_name}")
    
    prompt = f"""
    Act as an expert insurance risk analyst. 
    Analyze the climate risk for the following area: "{area_name}".
    
    Current Weather Context:
    - Temperature: {weather_context.get('temperature')}
    - Humidity: {weather_context.get('humidity')}
    - Wind: {weather_context.get('windSpeed')}
    - Precipitation: {weather_context.get('precipitation')}
    - Condition: {weather_context.get('status')}

    Provide a brief, professional paragraph (max 3 sentences) summarizing the climate risk profile for insurance purposes. 
    Focus on potential risks like flooding, structure damage, or business interruption based on the weather conditions.
    """

    # Try Gemini First
    try:
        response = await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        if response.text:
            return response.text
    except Exception as e:
        print(f"Gemini API Error (Risk Analysis): {e}. Falling back to OpenAI...")

    # Fallback to OpenAI
    if openai_client:
        try:
            response = await openai_client.chat.completions.create(
                model=OPENAI_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI API Error (Risk Analysis): {e}")

    return "AI Analysis: Moderate risk detected based on historical patterns. Continual monitoring recommended."

async def generate_monitoring_summary(start_location: str, end_location: str, start_weather: dict, end_weather: dict) -> dict:
    prompt = f"""
    Act as a Climate Risk Analyst.
    Compare and analyze the weather/climate between "{start_location}" and "{end_location}".
    
    Start Location Weather: {json.dumps(start_weather)}
    End Location Weather: {json.dumps(end_weather)}

    1. Determine the overall "risk_level" (Low, Medium, or High) for this region based on current conditions and typical climate patterns.
    2. detailed_forecast: A brief paragraph (3-4 sentences) forecasting the immediate climate patterns and probability of disasters (floods, storms, etc.).

    Return ONLY a valid JSON object with detailed_forecast and risk_level.
    {{
        "risk_level": "Medium",
        "detailed_forecast": "string"
    }}
    """

    # Try Gemini First
    try:
        response = await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        if response.text:
            return json.loads(response.text)
    except Exception as e:
        print(f"Gemini API Error (Monitoring Summary): {e}. Falling back to OpenAI...")

    # Fallback to OpenAI
    if openai_client:
        try:
            response = await openai_client.chat.completions.create(
                model=OPENAI_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"OpenAI API Error (Monitoring Summary): {e}")

    return {
        "risk_level": "Unknown",
        "detailed_forecast": "AI Analysis Unavailable."
    }

async def analyze_hazard_risks(location: str) -> dict:
    prompt = f"""
    Act as an expert Actuary and Climate Risk Analyst.
    Analyze the climate and environmental hazard probability for the following location: "{location}".

    1. Estimate localized hazard probabilities (0.0 to 1.0) for: flood, storm, rainfall, heatwave, drought, wind.
    2. Calculate an aggregate "hazard_probability_score" (0 to 100) based purely on the physical climate risks.
    3. detailed_analysis: Write a comprehensive, professional actuary report (3-4 paragraphs).
       - Cite specific hazard probabilities.
       - Explain the rationale behind the hazard score based on geographic and historical data.
       - Conclude with the implications for insurers (e.g., premium adjustments, exclusions).

    Return ONLY a valid JSON object with this exact structure:
    {{
        "hazard_probabilities": {{
            "flood": 0.0,
            "storm": 0.0,
            "rainfall": 0.0,
            "heatwave": 0.0,
            "drought": 0.0,
            "wind": 0.0
        }},
        "hazard_probability_score": 0.0,
        "detailed_analysis": "string"
    }}
    """

    # Try Gemini First
    try:
        response = await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        if response.text:
            return json.loads(response.text)
    except Exception as e:
        print(f"Gemini API Error (Hazard Analysis): {e}. Falling back to OpenAI...")

    # Fallback to OpenAI
    if openai_client:
        try:
            response = await openai_client.chat.completions.create(
                model=OPENAI_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"OpenAI API Error (Hazard Analysis): {e}")

    # Default fallback
    return {
        "hazard_probabilities": {
            "flood": 0.3,
            "storm": 0.2,
            "rainfall": 0.2,
            "heatwave": 0.2,
            "drought": 0.1,
            "wind": 0.1
        },
        "hazard_probability_score": 25.0,
        "detailed_analysis": "AI Analysis Unavailable. Standard risk profile applied."
    }
