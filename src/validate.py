import os
import json

def validate_raw_data(raw_files):
    """Validates raw extracted JSON files for required structure and missing data."""
    validation_results = {
        "total_files": len(raw_files),
        "valid_files": 0,
        "errors": [],
        "warnings": []
    }
    
    print("Starting data validation...")
    for file in raw_files:
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            city = data.get("city", "Unknown")
            
            # Check for required top-level keys
            if "hourly_aqi" not in data or "hourly_weather" not in data:
                validation_results["errors"].append(f"Missing 'hourly_aqi' or 'hourly_weather' in {file}")
                continue
                
            hourly_aqi = data["hourly_aqi"]
            hourly_weather = data["hourly_weather"]
            
            # Check for required data arrays
            aqi_arrays = ["time", "pm10", "pm2_5", "us_aqi"]
            weather_arrays = ["time", "temperature_2m"]
            
            missing_aqi = [arr for arr in aqi_arrays if arr not in hourly_aqi]
            missing_weather = [arr for arr in weather_arrays if arr not in hourly_weather]
            
            if missing_aqi or missing_weather:
                validation_results["errors"].append(f"Missing arrays in {city}. AQI: {missing_aqi}, Weather: {missing_weather}")
                continue
                
            # Check for length consistency
            aqi_lengths = [len(hourly_aqi[arr]) for arr in aqi_arrays]
            weather_lengths = [len(hourly_weather[arr]) for arr in weather_arrays]
            
            if len(set(aqi_lengths)) > 1 or len(set(weather_lengths)) > 1:
                validation_results["errors"].append(f"Inconsistent array lengths internally in {city}")
                continue
                
            # Check if time arrays match in length between weather and AQI
            if len(hourly_aqi["time"]) != len(hourly_weather["time"]):
                validation_results["errors"].append(f"AQI and Weather time length mismatch in {city}")
                continue
                
            # Check for Null values (Warnings, not strict errors, as sensors can go offline)
            null_count_pm10 = hourly_aqi["pm10"].count(None)
            null_count_pm25 = hourly_aqi["pm2_5"].count(None)
            null_count_aqi = hourly_aqi["us_aqi"].count(None)
            null_count_temp = hourly_weather["temperature_2m"].count(None)
            
            if null_count_pm10 > 0 or null_count_pm25 > 0 or null_count_aqi > 0 or null_count_temp > 0:
                validation_results["warnings"].append(f"{city}: Found nulls (PM10: {null_count_pm10}, PM2.5: {null_count_pm25}, AQI: {null_count_aqi}, Temp: {null_count_temp})")
                
            validation_results["valid_files"] += 1
            
        except Exception as e:
            validation_results["errors"].append(f"Error processing {file}: {str(e)}")
            
    print(f"Validation complete: {validation_results['valid_files']}/{validation_results['total_files']} files valid.")
    if validation_results["errors"]:
        print("Errors found:", validation_results["errors"])
        
    # Save validation report
    report_path = os.path.join("data", "processed", "validation_report.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(validation_results, f, indent=4)
        
    return validation_results

if __name__ == "__main__":
    import glob
    files = glob.glob(os.path.join("data", "raw", "*.json"))
    validate_raw_data(files)
