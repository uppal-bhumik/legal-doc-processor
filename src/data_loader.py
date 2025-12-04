"""
Data loader module for extracting text from contract PDFs.
"""

import os
import re
from pathlib import Path
from typing import List, Dict
import fitz  # PyMuPDF


def clean_text(text: str) -> str:
    """
    Normalize and clean extracted text from PDFs.
    
    Args:
        text: Raw text extracted from PDF
        
    Returns:
        Cleaned and normalized text
    """
    # Replace multiple newlines with a single space
    text = re.sub(r'\n+', ' ', text)
    
    # Replace multiple spaces with a single space
    text = re.sub(r'\s+', ' ', text)
    
    # Remove common page number patterns (e.g., "Page 1", "- 1 -", "[1]")
    text = re.sub(r'\bPage\s+\d+\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'-\s*\d+\s*-', '', text)
    text = re.sub(r'\[\s*\d+\s*\]', '', text)
    
    # Strip leading and trailing whitespace
    text = text.strip()
    
    return text


def load_contracts(folder_path: str) -> List[Dict[str, str]]:
    """
    Load all PDF contracts from the specified folder and extract their text.
    
    Args:
        folder_path: Path to the folder containing PDF files
        
    Returns:
        List of dictionaries with 'id' and 'text' keys for each contract
    """
    contracts = []
    folder = Path(folder_path)
    
    # Check if folder exists
    if not folder.exists():
        print(f"Warning: Folder '{folder_path}' does not exist.")
        return contracts
    
    # Get all PDF files in the folder
    pdf_files = sorted(folder.glob('*.pdf'))
    
    if not pdf_files:
        print(f"Warning: No PDF files found in '{folder_path}'.")
        return contracts
    
    print(f"Found {len(pdf_files)} PDF files. Processing...")
    
    for pdf_path in pdf_files:
        try:
            # Open the PDF
            doc = fitz.open(pdf_path)
            
            # Extract text from all pages
            full_text = ""
            for page_num in range(len(doc)):
                page = doc[page_num]
                full_text += page.get_text()
            
            # Close the document
            doc.close()
            
            # Clean the extracted text
            cleaned_text = clean_text(full_text)
            
            # Create contract entry
            contract_id = pdf_path.stem  # filename without extension
            contracts.append({
                'id': contract_id,
                'text': cleaned_text
            })
            
            print(f"✓ Loaded: {contract_id}")
            
        except Exception as e:
            print(f"✗ Warning: Failed to process '{pdf_path.name}': {str(e)}")
            continue
    
    print(f"\nSuccessfully loaded {len(contracts)} contracts.")
    return contracts


if __name__ == "__main__":
    # Test the data loader
    print("=" * 60)
    print("Testing Data Loader")
    print("=" * 60)
    
    # Load contracts from the raw_contracts folder
    contracts = load_contracts("data/raw_contracts/")
    
    # Display information about the first 3 contracts
    print("\n" + "=" * 60)
    print("First 3 Contracts Summary")
    print("=" * 60)
    
    for i, contract in enumerate(contracts[:3], 1):
        print(f"\nContract {i}:")
        print(f"  ID: {contract['id']}")
        print(f"  Character Count: {len(contract['text']):,}")
        print(f"  Text Preview: {contract['text'][:100]}...")
    
    print("\n" + "=" * 60)