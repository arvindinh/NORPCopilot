# NORPCopilot

NORPCopilot is a prototype system for scalable natural language querying over large databases.  
The project is inspired by the DBCopilot paper, which proposes separating the process into:

1. Schema routing – identifying the relevant tables in a database
2. SQL generation – generating the final SQL query from the routed schema

This project builds upon the schema preprocessing and vector-based retrieval pipelines by integrating LLM-based SQL generation and an automated evaluation footprint against the Spider dataset.

## Current Functionality

The current implementation supports:

- Extracting tables, columns, primary keys, and foreign keys from `.sql` schema files
- Converting the schema into a graph representation where tables are nodes and foreign key relationships are edges
- Embedding table summaries into vector representations using `sentence-transformers`
- Indexing and retrieving relevant schemas via a `FAISS` vector store given a natural language query
- Generating SQL queries from natural language questions and retrieved schemas using OpenAI LLMs
- Benchmarking the Text-to-SQL logic against the 1,034 queries in the Spider dataset
- Unit tests to verify schema extraction, graph construction, and embedding retrieval

The schema graph and vector index are queried sequentially by an LLM to generate context-aware SQL statements.

## Repository Structure

```text
NORPCopilot/
├── src/
│   └── norpcopilot/       # Core Python package
│       ├── schema/        # SQL parsing and schema extraction
│       ├── retrieval/     # Vector embedding and FAISS indexing
│       ├── graph/         # Schema graph construction
│       └── cli/           # Command-line entry points
├── data/
│   ├── processed/         # Extracted JSON schemas
│   └── raw/               # Input SQL DDL files
├── tests/                 # Full Pytest suite
└── pyproject.toml         # Package metadata and dependencies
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

### Extract Schema
Parse a `.sql` file into structured JSON:
```bash
python3 -m norpcopilot.schema.parser data/raw/netflixdb-mysql.sql --db-name netflixdb
```

### Route a Query
Find the most relevant tables for a natural language question:
```bash
python3 -m norpcopilot.cli.route \
  --schema_file data/processed/schemas.json \
  --query "What are the most popular movies by total hours viewed?" \
  --top_k 3
```

### Evaluate Spider Dataset Benchmark
Before executing the benchmark, ensure you download the official Spider dataset and extract its contents (including `tables.json`, `dev.json`, and the evaluation scripts) into the `data/spider/` directory.

Evaluate the Text-to-SQL accuracy on the Spider development set:
```bash
# Generate the SQL predictions
LLM_MODEL=gpt-4o python3 -m norpcopilot.cli.evaluate --top_k 3 --output results/evaluations/predictions.sql

# Compute exact match accuracy using Spider's official evaluation script
python3 data/spider/evaluation.py --gold data/spider/dev_gold.sql --pred results/evaluations/predictions.sql --db data/spider/database --table data/spider/tables.json --etype match
```

## Running Tests

```bash
source venv/bin/activate
pytest tests/ -v
```

The tests verify that:
- tables and columns are correctly extracted from SQL
- primary and foreign keys are detected
- the schema graph correctly represents table relationships
- vector embeddings are generated and retrieved correctly via FAISS
