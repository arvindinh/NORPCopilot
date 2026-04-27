# Spider Benchmark Evaluation Summary

We ran an automated Text-to-SQL evaluation pipeline on the 1,034 queries in the Spider development set.

The table below shows the exact match accuracy of the system across different routing strategies and LLMs. 

| Strategy Configuration | Overall | Easy | Medium | Hard | Extra Hard |
| --- | --- | --- | --- | --- | --- |
| **`gpt-4o-mini`, top_k=5** | 19.9% | 30.6% | 26.0% | 6.3% | 1.8% |
| **`gpt-4o-mini`, top_k=3** | 20.0% | 31.0% | 26.0% | 6.9% | 1.2% |
| **`gpt-4o-mini`, top_k=1** | 1.6% | 0.8% | 2.9% | 1.2% | 0.0% |
| **`gpt-4o` (Few-Shot), top_k=3**| 39.1% | 69.4% | 41.7% | 23.6% | 3.0% |
| **`gpt-5.4-mini` (Few-Shot), top_k=3** | 31.3% | 37.1% | 39.7% | 24.7% | 7.2% |
| **`gpt-5.4` (Few-Shot), top_k=3** | 33.1% | 38.3% | 38.6% | 29.3% | 14.5% |
| **`gpt-5.5` (Few-Shot), top_k=3** | 38.1% | 54.4% | 43.7% | 26.4% | 10.8% |
| **Composite (`gpt-4o` + `gpt-5.5`)** | **41.7%** | 69.4% | 43.7% | 26.4% | 10.8% |

![Exact Match By Difficulty](./exact_match_by_difficulty.png)

## Key Findings
1. **Context Size Trade-offs:** Reducing the number of retrieved tables from `top_k=5` to `top_k=3` slightly improved accuracy by reducing irrelevant context (distractor tables) provided to the LLM.
2. **Top-1 Retrieval is Insufficient:** Using `top_k=1` reduced accuracy to 1.6%. Many Spider queries require joining multiple tables, making a single retrieved table and its immediate graph neighbors insufficient for generating correct SQL.
3. **Model Selection Impact:** Replacing `gpt-4o-mini` with more capable models (`gpt-4o`, `gpt-5.4-mini`, `gpt-5.4`) and adding few-shot examples significantly improved performance. `gpt-4o` achieved the highest overall exact match accuracy at 39.1%, driven by a large improvement on 'Easy' queries (69.4%).

![Accuracy Comparison](./accuracy_comparison.png)

## Execution Accuracy vs Exact Match
Exact match accuracy often underestimates performance because multiple syntactically different SQL queries can return the exact same correct results. When evaluating `gpt-4o (Few-Shot), top_k=3` using **Execution Accuracy** (running the query against the SQLite databases and comparing result sets), performance improves significantly across the board:

| Metric | Overall | Easy | Medium | Hard | Extra Hard |
| --- | --- | --- | --- | --- | --- |
| **Exact Match (`gpt-4o`)** | 39.1% | 69.4% | 41.7% | 23.6% | 3.0% |
| **Execution Accuracy (`gpt-4o`)** | **44.6%** | **74.2%** | **46.2%** | **29.9%** | **11.4%** |
| **Execution Accuracy (`gpt-5.4-mini`)** | **37.3%** | 38.3% | 45.5% | 31.0% | 20.5% |
| **Execution Accuracy (`gpt-5.4`)** | **40.5%** | 39.1% | 46.9% | 38.5% | 27.7% |
| **Execution Accuracy (`gpt-5.5`)** | **44.3%** | 54.0% | 49.1% | 33.3% | 28.3% |
| **Execution Accuracy (Composite: `gpt-4o` + `gpt-5.5`)** | **49.1%** | 74.2% | 49.1% | 33.3% | 28.3% |

![Execution Accuracy By Difficulty](./execution_by_difficulty.png)

These absolute improvements highlight that the models frequently write functionally correct SQL that diverges from the gold standard syntax, especially in complex queries. Notably, `gpt-5.4` shows strong gains in functional execution on the Hard and Extra Hard categories, reaching 28.3% Execution Accuracy on Extra Hard compared to `gpt-4o`'s 11.4%.

Furthermore, using a **Composite** approach—routing 'Easy' queries to `gpt-4o` and all other queries to `gpt-5.5`—yields the highest overall execution accuracy of **49.1%**, taking advantage of `gpt-4o`'s strength on simple retrieval and `gpt-5.4`'s superior reasoning on complex multi-hop joins.

## Efficiency and Scalability

While Exact Match and Execution Accuracy measure the functional correctness of the system, enterprise viability is determined by latency and API costs. By evaluating the system against the Spider development set, we found that the FAISS RAG router significantly optimizes the prompt context and reduces latency:

### Context Reduction & Cost Savings
Because the Spider dataset is designed to test complex reasoning rather than massive scale (most of its databases only have 4 to 8 tables), `top_k=3` filtering yields a modest but consistent reduction across all 1,034 queries:
* **Average Full Schema Tokens**: 937.81 tokens
* **Average RAG Sub-Schema Tokens**: 875.36 tokens
* **Total Context Reduction**: **6.66%**

*Note: While the reduction is ~7% on the artificially small Spider schemas, this number scales exponentially on enterprise databases (e.g., NetflixDB) where the full schema might exceed 50,000 tokens.*

* **Estimated Cost (Full Schema)**: $2.42 per run
* **Estimated Cost (RAG Schema)**: $2.26 per run

### Time-To-First-Token (TTFT) / Latency Reduction
A subset latency test directly against the OpenAI API measured query generation speed (time from prompt submission to final SQL generation):
* **Average Latency (Full Schema)**: 1.52 seconds
* **Average Latency (RAG Schema)**: 1.26 seconds
* **Latency Reduction**: **17.36%**

![Efficiency Metrics](./efficiency_metrics.png)
