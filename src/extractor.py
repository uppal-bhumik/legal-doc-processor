"""
Contract data extraction module using OpenAI API.
"""

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def extract_contract_data(contract_text: str, model: str = "gpt-4o-mini") -> dict:
    """
    Extract key clauses and summary from a contract using OpenAI's API.
    
    Args:
        contract_text: The full text of the contract
        model: OpenAI model to use (default: gpt-4o-mini)
        
    Returns:
        Dictionary containing summary and extracted clauses
    """
    # Construct the system prompt
    system_prompt = """You are a legal AI assistant. Your job is to extract clauses and summarize contracts.

Output strictly valid JSON with the following keys:
- summary: A concise overview of the contract (100-150 words)
- termination_clause: The termination clause from the contract
- confidentiality_clause: The confidentiality clause from the contract
- liability_clause: The liability clause from the contract

If a clause is missing from the contract, return 'Not Found' for that key.
Keep the summary between 100-150 words."""

    # Construct the user prompt
    user_prompt = f"""Please analyze the following contract and extract the requested information:

{contract_text}"""

    try:
        # Make the API call with JSON response format
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3  # Lower temperature for more consistent extraction
        )
        
        # Parse the JSON response
        result = json.loads(response.choices[0].message.content)
        
        print(f"✓ Successfully extracted contract data using {model}")
        return result
        
    except Exception as e:
        print(f"✗ Error during extraction: {str(e)}")
        return {
            "summary": "Error: Extraction failed",
            "termination_clause": "Error: Extraction failed",
            "confidentiality_clause": "Error: Extraction failed",
            "liability_clause": "Error: Extraction failed"
        }


if __name__ == "__main__":
    # Test the extractor
    print("=" * 60)
    print("Testing Contract Extractor")
    print("=" * 60)
    
    # Import the data loader
    from src.data_loader import load_contracts
    
    # Load contracts
    print("\nLoading contracts...")
    contracts = load_contracts("data/raw_contracts/")
    
    if not contracts:
        print("Error: No contracts loaded. Please check the data folder.")
    else:
        # Extract data from the first contract
        print(f"\nExtracting data from first contract: {contracts[0]['id']}")
        print("-" * 60)
        
        extracted_data = extract_contract_data(contracts[0]['text'])
        
        # Pretty print the result
        print("\nExtracted Data:")
        print("=" * 60)
        print(json.dumps(extracted_data, indent=2))
        print("=" * 60)