# NORPCopilot

NORPCopilot is a prototype system for scalable natural language querying over large databases.  
The project is inspired by the DBCopilot paper, which proposes separating the process into:

1. Schema routing – identifying the relevant tables in a database
2. SQL generation – generating the final SQL query from the routed schema

This checkpoint focuses on building the schema preprocessing and vector-based retrieval pipeline.

## Current Functionality

The current implementation supports:

- Extracting tables, columns, primary keys, and foreign keys from `.sql` schema files
- Converting the schema into a graph representation where tables are nodes and foreign key relationships are edges
- Embedding table summaries into vector representations using `sentence-transformers`
- Indexing and retrieving relevant schemas via a `FAISS` vector store given a natural language query
- Unit tests to verify schema extraction, graph construction, and embedding retrieval

The schema graph and vector index will later be combined to support join path expansion and full SQL generation.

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
