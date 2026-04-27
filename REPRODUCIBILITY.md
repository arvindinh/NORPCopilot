# Reproducibility Guide: Spider Benchmark Evaluations

This guide provides step-by-step instructions for reproducing all the Exact Match, Execution Accuracy, and Efficiency metrics found in the final report.

Due to the size of the Spider development set (1,034 queries) and the cost of API inference, the evaluation process is decoupled into modular scripts.

---

## 1. Setting Up the Environment

Ensure your virtual environment is active and all dependencies are installed.
```bash
source venv/bin/activate
pip install -r requirements.txt
```
Ensure you have a valid `OPENAI_API_KEY` set in your `.env` file.

**Prerequisite: Download the Spider Dataset**
Because the official Spider dataset is extremely large, it is not included in this repository. Before running any evaluations, you must digitally download the official [Spider Dataset](https://yale-lily.github.io/spider) and safely extract its raw contents sequentially into the `data/spider/` directory.

Ensure the `data/spider/` directory explicitly holds the extracted Spider JSON components (e.g. `tables.json`, `dev.json`) and the `database/` folder.

---

## 2. Generate SQL Predictions
The first step in evaluation is running the NORPCopilot `evaluator` on the Spider dataset. This uses the FAISS graph-based RAG router to fetch context and pass it to the LLM.

To run an evaluation, specify the target model using the `LLM_MODEL` environment variable.

```bash
# Example: Evaluate gpt-4o using top_k=3 routing
LLM_MODEL=gpt-4o python3 -m norpcopilot.cli.evaluate \
    --top_k 3 \
    --output data/processed/predictions_gpt4o.sql
```
*Note: This script runs asynchronously. On 1,034 queries, it typically completes in 2-5 minutes depending on the model's latency.*

---

## 3. Calculate Exact Match and Execution Accuracy
Once the predictions file (`.sql`) is generated, run the official Spider evaluation suite to grade the SQL queries. The helper script `evaluate_spider.sh` wraps the complex argument passing.

```bash
# Example: Evaluate the predictions from the previous step
./evaluate_spider.sh data/processed/predictions_gpt4o.sql both
```
* Arguments:
  * `[predictions_file]`: The path to the generated predictions.
  * `[etype]`: The evaluation type (`match`, `exec`, or `both`).

This script will output the accuracy percentages broken down by query difficulty (`Easy`, `Medium`, `Hard`, `Extra Hard`).

---

## 4. Calculate Composite Routing Scores
Our report introduces a "Composite Routing" architecture that sends `Easy` queries to an efficient model (e.g., `gpt-4o`) and `Medium/Hard/Extra Hard` queries to a complex reasoning model (e.g., `gpt-5.5`).

Once you have gathered the individual model accuracies from Step 3, you can calculate the mathematical composite score using the `calculate_composite.py` script.

```bash
# Example usage using Exact Match scores
# gpt-4o Easy: 69.4%
# gpt-5.5 Medium: 43.7%, Hard: 26.4%, Extra Hard: 10.8%

python3 scripts/calculate_composite.py \
    --model1_easy 69.4 \
    --model2_medium 43.7 \
    --model2_hard 26.4 \
    --model2_extra 10.8
```

---

## 5. Measure Efficiency (Tokens & Latency)
To reproduce the Context Reduction metrics and API Latency speeds:

```bash
python3 scripts/measure_efficiency.py
```
This script computes the token length of the full schemas vs the RAG-routed sub-schemas across all 1,034 queries using `tiktoken`. It then runs a 10-query latency benchmark directly against the OpenAI API to compare Time-To-First-Token (TTFT).

---
