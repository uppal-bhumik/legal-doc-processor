# Legal Document Processing Pipeline

## 🚀 Overview
This project is an automated pipeline designed to analyze legal contracts using Large Language Models (LLMs). It processes PDF contracts to extract specific clauses (Termination, Confidentiality, Liability) and generates concise summaries.

**Features:**
* **Automated Extraction:** Identifies key legal clauses using GPT-4o-mini.
* **Smart Summarization:** Generates executive summaries for each contract.
* **Semantic Search (Bonus):** Includes a local vector search engine to query the contract database using natural language.

---

## 🛠️ Architecture Flow

The solution follows a modular ETL (Extract, Transform, Load) pattern:

```mermaid
graph LR
    A[Raw PDFs] -->|src.data_loader| B(Text Extraction & Cleaning)
    B -->|src.extractor| C{LLM Analysis}
    C -->|GPT-4o-mini| D[JSON Extraction]
    D -->|src.pipeline| E[Final CSV Report]
    E -->|src.semantic_search| F[Vector Embeddings]
```

**Pipeline Components:**

* **Ingestion:** `data_loader.py` reads raw PDFs using PyMuPDF for high-fidelity text extraction.
* **Extraction:** `extractor.py` sends the cleaned text to GPT-4o-mini using strict JSON mode to enforce schema adherence.
* **Vector Search:** `semantic_search.py` uses sentence-transformers (all-MiniLM-L6-v2) to embed the extracted data, enabling semantic queries like "Which contracts have a 30-day notice?".

---

## 📂 Project Structure

```
legal-doc-processor/
│
├── data/
│   ├── raw_contracts/       # Input PDF files (Not included in repo)
│   └── output/              # Final CSV results
│
├── src/
│   ├── __init__.py
│   ├── data_loader.py       # PDF parsing logic
│   ├── extractor.py         # OpenAI API integration
│   ├── pipeline.py          # Main execution script
│   └── semantic_search.py   # Bonus: Vector search engine
│
├── .env                     # API Keys (GitIgnored)
├── .gitignore               # Git ignore rules
├── requirements.txt         # Dependencies
└── README.md                # Documentation
```

---

## ⚡ How to Run

### 1. Setup Environment

```bash
# Clone the repository
git clone <your-repo-url>
cd legal-doc-processor

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Key

Create a `.env` file in the root directory:

```
OPENAI_API_KEY=your_sk_key_here
```

### 3. Prepare Data

Place your PDF contracts in the `data/raw_contracts/` folder.

### 4. Run Pipeline

```bash
# Run the extraction pipeline
python src/pipeline.py
```

The final report will be generated at `data/output/contract_analysis.csv`.

### 5. (Bonus) Run Semantic Search

After generating the CSV, you can search through your contracts:

```bash
# Fix potential TensorFlow conflicts first
export USE_TF=0  # On Linux/Mac
# OR
$env:USE_TF="0"  # On Windows PowerShell

# Run the search engine
python src/semantic_search.py
```

**Example queries:**
- "termination conditions and notice periods"
- "data protection and confidentiality requirements"
- "liability and indemnification clauses"

---

## 🧠 Approach & Design Decisions

**Model Selection:** GPT-4o-mini was chosen for its 128k token context window, allowing full document processing without complex chunking strategies.

**Vector Embeddings:** Used `all-MiniLM-L6-v2` for the search engine because it offers a high performance-to-speed ratio and runs efficiently on local CPU without requiring GPU acceleration.

**Error Handling:** Implemented robust try/except blocks throughout the pipeline to prevent batch job failures due to individual corrupt files or API errors.

**Data Security:** The `.gitignore` is configured to exclude sensitive data (`.env` files and the entire `data/` folder) to prevent accidental exposure of client contracts and API keys.

---

## 📊 Output Format

The pipeline generates a CSV file with the following structure:

| contract_id | summary | termination_clause | confidentiality_clause | liability_clause |
|-------------|---------|-------------------|----------------------|-----------------|
| contract_001 | Executive summary... | 30-day notice required... | Protected for 5 years... | Limited to $100k... |

---

## 🔧 Dependencies

- `openai` - OpenAI API client
- `python-dotenv` - Environment variable management
- `pymupdf` - High-performance PDF text extraction
- `pandas` - Data manipulation and CSV export
- `sentence-transformers` - Semantic embeddings for search
- `scikit-learn` - Cosine similarity calculations
- `tqdm` - Progress tracking

---

## 📝 License

This project is for demonstration purposes only.

---

## 👤 Author

Bhumik Uppal
