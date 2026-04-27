<img width="1920" height="959" alt="Screenshot 2026-04-26 at 8 32 07 PM" src="https://github.com/user-attachments/assets/7533801b-1f95-4c12-a68d-bd8f086ae130" />

# NORPCopilot

NORPCopilot is a prototype system for scalable natural language querying over large databases.  
The project is inspired by the DBCopilot paper, which proposes separating the process into:

1. Schema routing – identifying the relevant tables in a database
2. SQL generation – generating the final SQL query from the routed schema

This project builds upon the schema preprocessing and vector-based retrieval pipelines by integrating LLM-based SQL generation, an automated evaluation footprint against the Spider dataset, and a secure conversational UI.

## Current Functionality

The current implementation supports:

- **Interactive UI**: A full conversational web interface powered by `Streamlit` to query live databases.
- **Dynamic Schema Extraction**: Utilizing `SQLAlchemy` to dynamically reflect tables, columns, and foreign keys from live database URIs (PostgreSQL, MySQL, SQLite).
- **Graph Modeling**: Converting the schema into a mathematical `NetworkX` graph representation where tables are nodes and foreign key relationships are edges.
- **Zero-Shot Semantic Routing**: Embedding table summaries via `sentence-transformers` and retrieving context mathematically using a `FAISS` vector store.
- **Composite Routing Logic**: Programmatically routing queries based on difficulty tier, splitting workloads between `gpt-4o` (for simple retrievals) and `gpt-5.5` (for complex Chain-of-Thought reasoning).
- **Live Database Execution**: Automatically connecting to the live database URI to safely execute the generated SQL and return real-time results (via pandas dataframes) directly to the user.
- **Security Guardrails**: Leveraging `sqlglot` for deep AST-based static analysis to instantly block malicious execution payloads like `DROP` or `INSERT` before they ever reach the live database.
- **Automated Benchmarking**: An asynchronous testing pipeline to evaluate Exact Match and Execution Accuracy against the 1,034 queries in the Spider dataset.
- **Test-Driven Development**: Comprehensive Pytest suites verifying extraction, graph integrity, semantic matching, and execution security.

## Repository Structure

```text
NORPCopilot/
├── src/
│   └── norpcopilot/       # Core Python package
│       ├── schema/        # SQLAlchemy dynamic extraction
│       ├── retrieval/     # Vector embedding and FAISS indexing
│       ├── graph/         # Schema graph construction
│       ├── generation/    # Async LLM generation & prompting
│       ├── execution/     # AST security guardrails (sqlglot)
│       └── ui/            # Streamlit web application
├── data/                  # Processed schemas and SQLite proxy DBs
├── scripts/               # Benchmarking & efficiency calculation scripts
├── tests/                 # Full Pytest suite
└── REPRODUCIBILITY.md     # Definitive benchmark reproduction guide
```

## Setup

A `run.sh` script is provided to automatically create a virtual environment, install dependencies, and run the pipeline.

```bash
./run.sh
```

**Environment Variables**
Set your OpenAI API key to enable SQL generation:
```bash
echo "OPENAI_API_KEY=your-api-key" >> .env
```

Alternatively, you can install the package manually:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

## Usage

### Run the Web UI
Launch the interactive Streamlit chat interface:
```bash
streamlit run src/norpcopilot/ui/app.py
```

### Extract Schema
The system supports two methods of schema extraction into structured JSON:

**Option 1: Live Database URI (Dynamic)**
Dynamically parse a live database URI (PostgreSQL, MySQL, SQLite) using SQLAlchemy:
```bash
python3 -m norpcopilot.schema.db_connector --db-uri sqlite:///data.db --db-name mydb
```

**Option 2: Static SQL File (Manual)**
Parse a raw `.sql` database schema file manually:
```bash
python3 -m norpcopilot.schema.parser data/raw/netflixdb-mysql.sql --db-name netflixdb
```

### Route a Query
Find the most relevant tables for a natural language question via FAISS:
```bash
python3 -m norpcopilot.cli.route \
  --schema_file data/processed/schemas.json \
  --query "What are the most popular movies by total hours viewed?" \
  --top_k 3
```

## Reproducing Benchmarks
**Prerequisite: Download the Spider Dataset**
Because the official Spider dataset is extremely large, it is not included in this repository. Before running any evaluations, you must digitally download the official [Spider Dataset](https://yale-lily.github.io/spider) and safely extract its raw contents sequentially into the `data/spider/` directory.

To reproduce the efficiency metrics and mathematical composite routing performance reported in the paper, please refer to the detailed instructions in **`REPRODUCIBILITY.md`**.

## Running Tests

```bash
source venv/bin/activate
pytest tests/ -v
```

The comprehensive Pytest suite mathematically guarantees that:
- live schema constraints (PKs/FKs) are accurately mapped
- the schema graph traverses 1-hop dependencies without infinite circular loops
- destructive AST nodes (`DROP`, `DELETE`) are universally blocked by the security execution guardrails.
