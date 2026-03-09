# NORPCopilot

NORPCopilot is a prototype system for scalable natural language querying over large databases.  
The project is inspired by the DBCopilot paper, which proposes separating the process into:

1. Schema routing – identifying the relevant tables in a database
2. SQL generation – generating the final SQL query from the routed schema

This checkpoint focuses on building the schema preprocessing pipeline.

## Current Functionality

The current implementation supports:

- Extracting tables, columns, primary keys, and foreign keys from .sql schema files
- Converting the schema into a graph representation where tables are nodes and foreign key relationships are edges
- Deterministically serializing the schema graph into a depth-first sequence for downstream processing
- Unit tests to verify schema extraction, graph construction, and serialization

This graph will later be used for join path discovery and schema routing.

## Repository Structure

```text
data/
  processed/          # output json
  raw/                # input sql files
  
scripts/
  extract_schema.py   # extract schema information from SQL files
  create_graph.py     # build a graph representation of the schema
  serialize_schema.py # serialize schema graphs into sequence strings

tests/
  test_extract_schema.py
  test_create_graph.py
  test_serialize_schema.py
  data/                # test json schemas
```

## Setup

A `run.sh` script is provided to automatically create a virtual environment, install dependencies, and run the schema extractor.

```bash
./run.sh
```

Alternatively, you can manually set it up:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 scripts/extract_schema.py data/raw/netflixdb-mysql.sql --db-name netflixdb
```

## Running Tests

A `run_tests.sh` script is provided to automatically run the tests with the correct environment variables.

```bash
./run_tests.sh
```

Alternatively, you can manually run them:

```bash
source venv/bin/activate
PYTHONPATH=. pytest
```

The tests verify that:
- tables and columns are correctly extracted
- primary and foreign keys are detected
- the schema graph correctly represents table relationships
- schemas can be accurately serialized through deterministic DFS traversal
