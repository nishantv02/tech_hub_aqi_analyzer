import os
import sys

# Ensure src module can be imported
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from extract import extract_data
from validate import validate_raw_data
from transform import transform_data

def run_etl():
    print("========================================")
    print("Starting ETL Pipeline: Indian Tech Hubs AQI")
    print("========================================")
    
    # Step 1: Extract
    print("\n--- Step 1: Extraction ---")
    raw_files = extract_data()
    
    if not raw_files:
        print("Extraction failed. No files generated.")
        return
        
    # Step 2: Validate
    print("\n--- Step 2: Validation ---")
    validation_results = validate_raw_data(raw_files)
    
    if validation_results["valid_files"] == 0:
        print("Validation failed for all files. Stopping pipeline.")
        return
        
    # Step 3: Transform
    print("\n--- Step 3: Transformation ---")
    output_file = transform_data(raw_files)
    
    print("\n========================================")
    print(f"ETL Pipeline Completed Successfully!")
    print(f"Final analytical dataset available at: {output_file}")
    print("========================================")

if __name__ == "__main__":
    run_etl()
