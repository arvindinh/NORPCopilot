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

## Key Findings
1. **Context Size Trade-offs:** Reducing the number of retrieved tables from `top_k=5` to `top_k=3` slightly improved accuracy by reducing irrelevant context (distractor tables) provided to the LLM.
2. **Top-1 Retrieval is Insufficient:** Using `top_k=1` reduced accuracy to 1.6%. Many Spider queries require joining multiple tables, making a single retrieved table and its immediate graph neighbors insufficient for generating correct SQL.
3. **Model Selection Impact:** Replacing `gpt-4o-mini` with more capable models (`gpt-4o`, `gpt-5.4-mini`, `gpt-5.4`) and adding few-shot examples significantly improved performance. `gpt-4o` achieved the highest overall exact match accuracy at 39.1%, driven by a large improvement on 'Easy' queries (69.4%).
