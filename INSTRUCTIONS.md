# Project Instructions

This project can currently extract schemas from SQL files into a JSON structure, parse them into a graph format, generate vector embeddings, retrieve relevant schemas via FAISS for natural language queries, and execute parallelized Text-to-SQL logic block generations targeting models like `gpt-4o` evaluated natively against contexts like the Spider dataset.

## AI Workflow

To build and run the project, there are two simple commands you will likely need to know depending on what you want to do:

### 1. Extracting the Schema and Routing Queries
To set up the environment, install the dependencies, extract the schema from `data/raw/netflixdb-mysql.sql` into `data/processed/schemas.json`, and route a sample natural language query, simply run:

```bash
./run.sh
```

**Notes on `./run.sh`:**
- You **can** safely run `./run.sh` multiple times. 
- Running it multiple times will completely **replace/overwrite** the existing `data/processed/schemas.json` file on each run (it does *not* append to the end of the file or merge the contents).
- After extraction, it will run a sample query to demonstrate identifying the most relevant tables.

### 2. Testing the Project
To run all of the pytest unit tests and ensure the schema extraction, graph logic, and vector retrieval work smoothly, simply run:

```bash
./run_tests.sh
```

This will automatically handle activating the environment, installing any newly required packages from `requirements.txt`, and running all test cases.

### 3. Evaluating Spider Benchmarks
To seamlessly test the Text-to-SQL logic against the full 1,034 query Spider validation set, you will natively need an OpenAI environment integration.
**Prerequisite**: Before executing the benchmarks, ensure you digitally download the official [Spider Dataset](https://yale-lily.github.io/spider) and safely extract its raw contents sequentially into the `data/spider/` directory.

Ensure your `.env` securely holds your API key (`OPENAI_API_KEY=your-api-key`), and the `data/spider/` directory explicitly holds the extracted Spider JSON components (e.g. `tables.json`, `dev.json`).

Run the automated evaluations:
```bash
# Safely sequence the LLM predictions
./venv/bin/python -m norpcopilot.cli.evaluate --top_k 3 --output results/evaluations/predictions.sql

# Compute precise benchmark capabilities via Yale's evaluator
./venv/bin/python data/spider/evaluation.py --gold data/spider/dev_gold.sql --pred results/evaluations/predictions.sql --db data/spider/database --table data/spider/tables.json --etype match
```
*Tip: The engine naturally routes over `gpt-4o`. You can swap processing capabilities dynamically by prepending `LLM_MODEL=gpt-5.4-mini` to your invocation.*
