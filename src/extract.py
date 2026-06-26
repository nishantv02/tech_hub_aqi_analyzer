import requests
import json
import os
from datetime import datetime

# Coordinates for major Indian Tech Hubs
CITIES = {
    "Bengaluru": {"lat": 12.9716, "lon": 77.5946},
    "Pune": {"lat": 18.5204, "lon": 73.8567},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
    "New Delhi": {"lat": 28.6139, "lon": 77.2090},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777},
    "Chennai": {"lat": 13.0827, "lon": 80.2707}
}

AQI_API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

def extract_data():
    """Extracts last 30 days of AQI and Weather data for major Indian cities."""
    raw_data_dir = os.path.join("data", "raw")
    os.makedirs(raw_data_dir, exist_ok=True)
    
    extracted_files = []
    
    print("Starting data extraction...")
    for city, coords in CITIES.items():
        print(f"Fetching AQI and Weather data for {city}...")
        
        # 1. Fetch AQI Data
        aqi_params = {
            "latitude": coords["lat"],
            "longitude": coords["lon"],
            "hourly": "pm10,pm2_5,us_aqi",
            "past_days": 30,
            "forecast_days": 1,
            "timezone": "Asia/Kolkata"
        }
        
        aqi_response = requests.get(AQI_API_URL, params=aqi_params)
        
        # 2. Fetch Weather Data (for Misery Index)
        weather_params = {
            "latitude": coords["lat"],
            "longitude": coords["lon"],
            "hourly": "temperature_2m",
            "past_days": 30,
            "forecast_days": 1,
            "timezone": "Asia/Kolkata"
        }
        
        weather_response = requests.get(WEATHER_API_URL, params=weather_params)
        
        if aqi_response.status_code == 200 and weather_response.status_code == 200:
            aqi_data = aqi_response.json()
            weather_data = weather_response.json()
            
            # Merge datasets
            combined_data = {
                "city": city,
                "hourly_aqi": aqi_data.get("hourly", {}),
                "hourly_weather": weather_data.get("hourly", {})
            }
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(raw_data_dir, f"{city.replace(' ', '_')}_{timestamp}.json")
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(combined_data, f, indent=4)
            
            extracted_files.append(filename)
        else:
            print(f"Failed to fetch data for {city}. AQI Status: {aqi_response.status_code}, Weather Status: {weather_response.status_code}")
            
    print("Data extraction complete.")
    return extracted_files

if __name__ == "__main__":
    extract_data()
