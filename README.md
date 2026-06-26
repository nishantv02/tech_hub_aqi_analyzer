# Corporate Relocation Risk & Logistics Analyzer 🏢

This project is an end-to-end data engineering pipeline and Streamlit dashboard built to analyze Air Quality Index (AQI) and Weather data across major Indian Tech Hubs. 

**Business Use Case**: This application acts as a "Corporate HR & Real Estate" dashboard. By analyzing historical AQI and Temperature data for cities like Bengaluru, Pune, Hyderabad, New Delhi, Mumbai, and Chennai, executives can make data-driven decisions. The dashboard calculates a "Corporate Misery Index," tracks "Mandatory Work-From-Home (WFH)" days due to severe pollution, and estimates the resulting financial impact on productivity and healthcare costs per 1,000 employees.

**API Used**: [Open-Meteo Air Quality & Weather Forecast APIs](https://open-meteo.com/)
*   **Keyless & Free**: No API key or authentication is required. 
*   It provides highly reliable historical and forecast air quality and temperature data.

## Project Structure

```
/
├── README.md                  # Setup, run instructions, and project documentation
├── requirements.txt           # Python dependencies
├── app.py                     # Streamlit application (Dashboard)
├── etl.py                     # Main ETL data processing script
├── data/
│   ├── raw/                   # Raw JSON extracts from the API
│   └── processed/             # Cleaned analytical data (CSV) and Validation Report
├── ai_transcript/             # Full AI conversation transcript used during the assignment
│   └── transcript.txt         
├── src/
│   ├── extract.py             # API interaction logic (AQI & Weather)
│   ├── transform.py           # Data cleaning, interpolation, and business logic
│   └── validate.py            # Data quality validation logic
```

## How to Run Locally

You can run this project locally without any Docker containers, external databases, or complex configurations.

1. **Clone the repository and enter the folder**:
   ```bash
   git clone <repository-url>
   cd <repository-folder>
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv .venv
   
   # Windows: 
   .venv\Scripts\activate
   
   # macOS/Linux: 
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the ETL Pipeline** (Extracts data, validates it, and processes it):
   ```bash
   python etl.py
   ```

5. **Start the Streamlit Dashboard**:
   ```bash
   streamlit run app.py
   ```

## ETL Design & Data Model

1.  **Extract**: Connects to the Open-Meteo APIs using `requests`. Fetches the last 30 days of hourly PM10, PM2.5, US AQI, and Temperature for 6 Indian tech hubs. Merges AQI and Weather data and saves the raw response to `/data/raw/` as JSON files.
2.  **Validate**: Reads the raw JSON files and performs quality checks: ensuring expected arrays exist, checking array length consistency, matching timeframes across endpoints, and identifying `null` sensor readings. Generates a `validation_report.json`.
3.  **Transform**: Flattens nested JSON into a Pandas DataFrame. Uses linear interpolation to handle missing sensor data. Aggregates hourly data into daily averages. Applies business logic to calculate the `misery_index`, boolean `wfh_mandate`, and estimated `financial_impact` per 1000 employees. Results are saved to `/data/processed/`.

## Data Quality Checks

The pipeline includes built-in data quality validation:
*   **Structural Integrity:** Verifies all API responses contain the required arrays.
*   **Completeness Checks:** Checks for array length mismatches internally and across the two merged APIs.
*   **Null Monitoring:** Tracks the number of null readings per city (surfaced in the dashboard).

## Assumptions & Limitations
*   The data represents a generalized coordinate for each city, which might not reflect hyper-local variations.
*   The Financial Estimator logic (e.g., ₹1,500 cost for AQI > 200) is fictional business logic created for the purpose of demonstrating analytical layering.
*   Missing data is handled via linear interpolation. If a city's sensor goes completely offline for 30 days, the data defaults to 0 to prevent pipeline crashes.

## AI Usage
AI was heavily utilized during the ideation, design, and coding of this assignment. See `/ai_transcript/transcript.txt` for the full transcript detailing how the business use-case was chosen, how the APIs were evaluated, and how the advanced business metrics (Misery Index, Financial Estimator) were iterated upon.
