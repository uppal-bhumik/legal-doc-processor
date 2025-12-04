"""
Main pipeline for processing contracts and extracting data.
"""

import os
import pandas as pd
from tqdm import tqdm
from pathlib import Path

from src.data_loader import load_contracts
from src.extractor import extract_contract_data


def run_pipeline():
    """
    Main pipeline function that loads contracts, extracts data, and saves results.
    """
    print("=" * 70)
    print("CONTRACT ANALYSIS PIPELINE")
    print("=" * 70)
    
    # Define paths
    input_path = "data/raw_contracts/"
    output_path = "data/output/contract_analysis.csv"
    
    # Ensure output directory exists
    output_dir = Path(output_path).parent
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"✓ Output directory ready: {output_dir}")
    
    # Step 1: Load contracts
    print("\n" + "-" * 70)
    print("STEP 1: Loading Contracts")
    print("-" * 70)
    contracts = load_contracts(input_path)
    
    if not contracts:
        print("Error: No contracts loaded. Exiting pipeline.")
        return
    
    print(f"\n✓ Loaded {len(contracts)} contracts successfully")
    
    # Step 2: Extract data from each contract
    print("\n" + "-" * 70)
    print("STEP 2: Extracting Contract Data")
    print("-" * 70)
    
    results = []
    
    for contract in tqdm(contracts, desc="Processing contracts", unit="contract"):
        # Extract data using the LLM
        extracted = extract_contract_data(contract['text'])
        
        # Build result dictionary
        result = {
            'contract_id': contract['id'],
            'summary': extracted.get('summary', 'Error'),
            'termination_clause': extracted.get('termination_clause', 'Error'),
            'confidentiality_clause': extracted.get('confidentiality_clause', 'Error'),
            'liability_clause': extracted.get('liability_clause', 'Error')
        }
        
        results.append(result)
    
    # Step 3: Save results to CSV
    print("\n" + "-" * 70)
    print("STEP 3: Saving Results")
    print("-" * 70)
    
    # Convert to DataFrame
    df = pd.DataFrame(results)
    
    # Save to CSV
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    print(f"✓ Results saved successfully to: {output_path}")
    print(f"✓ Total contracts processed: {len(results)}")
    
    # Display summary statistics
    print("\n" + "-" * 70)
    print("SUMMARY")
    print("-" * 70)
    print(f"Total Contracts: {len(df)}")
    print(f"Columns: {', '.join(df.columns)}")
    print(f"Output File Size: {os.path.getsize(output_path) / 1024:.2f} KB")
    
    # Display sample of results
    print("\n" + "-" * 70)
    print("SAMPLE RESULTS (First 3 Contracts)")
    print("-" * 70)
    print(df.head(3).to_string(index=False))
    
    print("\n" + "=" * 70)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 70)


if __name__ == "__main__":
    run_pipeline()