import os
import json
import pandas as pd

def transform_data(raw_files):
    """Transforms raw JSON data into a clean pandas DataFrame with Phase 2 metrics."""
    print("Starting data transformation...")
    
    all_records = []
    
    for file in raw_files:
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        city = data.get("city")
        hourly_aqi = data.get("hourly_aqi", {})
        hourly_weather = data.get("hourly_weather", {})
        
        times = hourly_aqi.get("time", [])
        pm10 = hourly_aqi.get("pm10", [])
        pm2_5 = hourly_aqi.get("pm2_5", [])
        us_aqi = hourly_aqi.get("us_aqi", [])
        temps = hourly_weather.get("temperature_2m", [])
        
        for i in range(len(times)):
            record = {
                "city": city,
                "timestamp": times[i] if i < len(times) else None,
                "pm10": pm10[i] if i < len(pm10) else None,
                "pm2_5": pm2_5[i] if i < len(pm2_5) else None,
                "us_aqi": us_aqi[i] if i < len(us_aqi) else None,
                "temperature": temps[i] if i < len(temps) else None
            }
            all_records.append(record)
            
    df = pd.DataFrame(all_records)
    
    # Convert timestamp to datetime and extract date
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['date'] = df['timestamp'].dt.date
    
    # Impute missing values with linear interpolation
    df = df.sort_values(by=['city', 'timestamp'])
    df[['pm10', 'pm2_5', 'us_aqi', 'temperature']] = df.groupby('city')[['pm10', 'pm2_5', 'us_aqi', 'temperature']].transform(lambda x: x.interpolate(method='linear', limit_direction='both'))
    df = df.fillna(0) # Fallback for completely missing columns
    
    # Phase 2: Hourly Misery Index = (AQI / 100) + (Temperature / 30)
    df['misery_index'] = (df['us_aqi'] / 100.0) + (df['temperature'] / 30.0)
    
    # Calculate daily averages
    daily_df = df.groupby(['city', 'date']).agg({
        'pm10': 'mean',
        'pm2_5': 'mean',
        'us_aqi': 'mean',
        'temperature': 'mean',
        'misery_index': 'mean'
    }).reset_index()
    
    # Risk Category
    def categorize_aqi(aqi):
        if aqi <= 50: return "Good"
        elif aqi <= 100: return "Moderate"
        elif aqi <= 150: return "Unhealthy for Sensitive Groups"
        elif aqi <= 200: return "Unhealthy"
        elif aqi <= 300: return "Very Unhealthy"
        else: return "Hazardous"
        
    daily_df['risk_category'] = daily_df['us_aqi'].apply(categorize_aqi)
    
    # Phase 2: WFH Mandate (True if AQI > 150)
    daily_df['wfh_mandate'] = daily_df['us_aqi'] > 150
    
    # Phase 2: Financial Impact Estimator (Cost per 1,000 employees)
    def calculate_cost(aqi):
        if aqi > 300: return 3000
        elif aqi > 200: return 1500
        elif aqi > 100: return 500
        return 0
        
    daily_df['financial_impact'] = daily_df['us_aqi'].apply(calculate_cost)
    
    # Save transformed data
    processed_dir = os.path.join("data", "processed")
    os.makedirs(processed_dir, exist_ok=True)
    
    output_path = os.path.join(processed_dir, "daily_aqi_data.csv")
    daily_df.to_csv(output_path, index=False)
    
    hourly_output_path = os.path.join(processed_dir, "hourly_aqi_data.csv")
    df.to_csv(hourly_output_path, index=False)
    
    print(f"Data transformation complete. Saved to {output_path}")
    return output_path

if __name__ == "__main__":
    import glob
    files = glob.glob(os.path.join("data", "raw", "*.json"))
    transform_data(files)
