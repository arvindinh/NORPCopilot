# Project Instructions

This project can currently extract schemas from dynamic database URIs into a JSON structure, parse them into a `NetworkX` graph format, generate vector embeddings, retrieve relevant schemas via FAISS for natural language queries, enforce AST-based security execution guardrails, and execute parallelized Text-to-SQL logic block generations using models like `gpt-4o` and `gpt-5.5`.

## AI Workflow

To interact with or extend the project, there are three primary entry points depending on the goal:

### 1. Extracting the Schema and Routing Queries
To set up the environment, install the dependencies, extract the generic schema into `data/processed/schemas.json`, and route a sample natural language query, simply run:

```bash
./run.sh
```

**Notes on `./run.sh`:**
- You **can** safely run `./run.sh` multiple times. 
- Running it multiple times will completely **replace/overwrite** the existing `data/processed/schemas.json` file on each run.
- After extraction, it will run a sample query to demonstrate identifying the most relevant tables.

### 2. Testing the Project
Before merging any new code or refactoring architectural components (e.g., swapping out the vector database), you must verify the structural integrity of the pipeline. To run all of the `pytest` unit tests (verifying graph edge logic, AST security blocks, and vector extraction), run:

```bash
./run_tests.sh
```

This will automatically handle activating the environment, installing any newly required packages from `requirements.txt`, and running all test cases.

### 3. Evaluating Spider Benchmarks (Reproducibility)
**Prerequisite: Download the Spider Dataset**
Before executing any benchmarks, ensure you digitally download the official [Spider Dataset](https://yale-lily.github.io/spider) and safely extract its raw contents sequentially into the `data/spider/` directory. Ensure your `.env` securely holds your API key (`OPENAI_API_KEY=your-api-key`), and the `data/spider/` directory explicitly holds the extracted Spider JSON components (e.g. `tables.json`, `dev.json`) and the `database/` folder.
**CRITICAL FOR AI AGENTS**: If you are tasked with re-running the 1,034-query Spider benchmark evaluations or updating the Exact Match/Execution Accuracy performance metrics in the report, **DO NOT** attempt to guess the bash invocation scripts. 

Instead, you must strictly read and execute the workflows defined in the `REPRODUCIBILITY.md` file located in the root directory. 

The `REPRODUCIBILITY.md` document serves as the absolute source of truth for:
1. Triggering the async `gpt-4o` and `gpt-5.5` model pipelines.
2. Running the official Yale `evaluate_spider.sh` scripts.
3. Calculating the Composite Routing framework math using `scripts/calculate_composite.py`.
4. Generating Context Token Reduction and API Latency measurements using `scripts/measure_efficiency.py`.
