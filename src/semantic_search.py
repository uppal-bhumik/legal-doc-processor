"""
Semantic search engine for contract analysis using sentence transformers.
"""

import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from pathlib import Path


class ContractSearchEngine:
    """
    Semantic search engine for finding relevant contracts based on natural language queries.
    """
    
    def __init__(self, csv_path: str = "data/output/contract_analysis.csv"):
        """
        Initialize the search engine by loading contracts and generating embeddings.
        
        Args:
            csv_path: Path to the contract analysis CSV file
        """
        print("=" * 70)
        print("INITIALIZING CONTRACT SEARCH ENGINE")
        print("=" * 70)
        
        # Check if CSV exists
        if not Path(csv_path).exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
        
        # Load the CSV
        print(f"\n✓ Loading contracts from: {csv_path}")
        self.df = pd.read_csv(csv_path)
        
        # Validate required columns
        required_columns = ['contract_id', 'summary', 'termination_clause', 
                          'confidentiality_clause', 'liability_clause']
        missing_columns = [col for col in required_columns if col not in self.df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        if len(self.df) == 0:
            raise ValueError("CSV file is empty. Please run the pipeline first.")
        
        print(f"✓ Loaded {len(self.df)} contracts")
        
        # Prepare searchable text by combining all fields
        print("\n✓ Preparing searchable text...")
        self.df['searchable_text'] = (
            self.df['summary'].fillna('') + ' ' +
            self.df['termination_clause'].fillna('') + ' ' +
            self.df['confidentiality_clause'].fillna('') + ' ' +
            self.df['liability_clause'].fillna('')
        ).str.strip()
        
        # Initialize the sentence transformer model
        print("✓ Loading embedding model (all-MiniLM-L6-v2)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Generate embeddings for all contracts
        print("✓ Generating embeddings for all contracts...")
        self.embeddings = self.model.encode(
            self.df['searchable_text'].tolist(),
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        print(f"✓ Generated embeddings with shape: {self.embeddings.shape}")
        print("\n" + "=" * 70)
        print("SEARCH ENGINE READY")
        print("=" * 70 + "\n")
    
    def search(self, query: str, top_k: int = 3) -> list:
        """
        Search for contracts most similar to the given query.
        
        Args:
            query: Natural language search query
            top_k: Number of top results to return
            
        Returns:
            List of dictionaries containing contract_id, summary, and similarity_score
        """
        if not query.strip():
            return []
        
        # Encode the query
        query_embedding = self.model.encode([query], convert_to_numpy=True)
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_embedding, self.embeddings)[0]
        
        # Get top k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Prepare results
        results = []
        for idx in top_indices:
            results.append({
                'contract_id': self.df.iloc[idx]['contract_id'],
                'summary': self.df.iloc[idx]['summary'],
                'similarity_score': float(similarities[idx])
            })
        
        return results


def main():
    """
    Main function to run the interactive search interface.
    """
    try:
        # Initialize the search engine
        engine = ContractSearchEngine()
        
        # Interactive search loop
        print("Interactive Search Interface")
        print("=" * 70)
        print("Enter your queries to search through contracts.")
        print("Type 'exit' or 'quit' to end the session.\n")
        
        while True:
            # Get user input
            query = input("Enter a query (or 'exit' to quit): ").strip()
            
            # Check for exit commands
            if query.lower() in ['exit', 'quit', 'q']:
                print("\n✓ Exiting search engine. Goodbye!")
                break
            
            # Skip empty queries
            if not query:
                print("Please enter a valid query.\n")
                continue
            
            # Perform search
            print("\n" + "-" * 70)
            print(f"Search Results for: \"{query}\"")
            print("-" * 70)
            
            results = engine.search(query, top_k=3)
            
            if not results:
                print("No results found.\n")
                continue
            
            # Display results
            for i, result in enumerate(results, 1):
                score = result['similarity_score']
                contract_id = result['contract_id']
                summary = result['summary']
                
                # Truncate summary for display
                summary_snippet = summary[:200] + "..." if len(summary) > 200 else summary
                
                print(f"\n{i}. Contract: {contract_id}")
                print(f"   Similarity Score: {score:.4f}")
                print(f"   Summary: {summary_snippet}")
            
            print("\n" + "-" * 70 + "\n")
    
    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}")
        print("Please run the pipeline first: python src/pipeline.py\n")
    except ValueError as e:
        print(f"\n✗ Error: {e}\n")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}\n")


if __name__ == "__main__":
    main()