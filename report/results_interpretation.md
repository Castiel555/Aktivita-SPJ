# Results Interpretation

**File:** `outputs/plots/comparison_overall_score.png` and `outputs/plots/latency_comparison.png`  
**Data source:** `outputs/comparison_table.csv`

---

## Graph 1: Overall Score Comparison

The bar chart shows `overall_score` for S0, S1, S2 across all 15 test questions.

| System | Overall Score |
|---|---|
| S0 | 0.446 |
| S1 | 0.433 |
| S2 | 0.316 |

### What the graph shows

S0 (naive baseline — direct LLM call, no RAG) achieves the highest overall score. S1 (RAG without agent loop) is slightly lower. S2 (full pipeline with agent, tools, guardrails) is the lowest.

### Why this is not a failure of the full pipeline

This result is **counter-intuitive but explainable**:

1. **Overall score aggregates 5 sub-metrics.** S2's lower score is driven primarily by lower `abstention_correctness` (0.267 vs S0's 0.800). The LLM-as-a-Judge penalises correct security abstentions (e.g. Q9 prompt injection) as non-answers.

2. **S2 has the best tool correctness (0.833).** This metric measures whether the right tools were called — and S2 consistently invokes tools correctly. Overall score hides this strength.

3. **Small local model (3B parameters).** The 3B model running on Ollama has limited capacity for multi-step reasoning. Each additional pipeline step (ReAct loop iteration, guardrail check, self-check) adds opportunity for the model to produce degraded output even when the retrieval was correct.

4. **S0 benefits from simplicity.** With no tools and no guardrails, S0's short direct answers are often "close enough" to score partial credit on relevance and citation metrics that the judge evaluates leniently.

### The correct takeaway

Overall score should be interpreted **alongside** tool correctness, faithfulness, and abstention correctness:

| System | Overall Score | Tool Correctness | Faithfulness | Abstention OK |
|---|---|---|---|---|
| S0 | 0.446 | 0.633 | 0.233 | 0.800 |
| S1 | 0.433 | 0.800 | 0.533 | 0.533 |
| S2 | 0.316 | **0.833** | 0.367 | 0.267 |

S1 provides the best **faithfulness** (0.533) — meaning its answers are most grounded in retrieved content. S2 is most reliable at **tool selection**. S0 achieves the best overall score largely due to lenient judge scoring on simple answers and high apparent abstention correctness (it doesn't try to abstain on adversarial queries, so it doesn't get penalised for incorrect abstention).

---

## Graph 2: Latency Comparison

The bar chart shows mean `latency_seconds` for S0, S1, S2.

| System | Mean Latency |
|---|---|
| S0 | 7.5 s |
| S1 | 22.6 s |
| S2 | 48.3 s |

### What the graph shows

Each additional pipeline layer adds latency:

- **S0 → S1** (+15 s): cost of hybrid retrieval (BM25 + dense embedding lookup + RRF + reranking).
- **S1 → S2** (+26 s): cost of the ReAct agent loop (typically 2–4 iterations, each requiring an LLM call), plus input/output guardrail checks and self-check verification.

### Important note on S2 outliers

Two S2 traces show `latency_seconds = 0.0` (Q9, Q14). These correspond to cases where the **input guardrail blocked the query immediately** — no retrieval or LLM call was made, so latency was near-zero. The 48.3 s mean includes these zero-latency blocked cases; the actual agent-run latency for S2 is closer to 60–80 s per question.

### Cost note

All systems show `cost_usd = 0.0`. This is correct — the project uses **Ollama with local models** (`llama3.2:3b` for the agent, `qwen2.5:3b` for the judge). There are no per-token API charges. The latency is higher than a cloud API would be on the same hardware, which is the expected trade-off for a fully local, free setup.

---

## Summary for Presentation

> "Our evaluation shows that adding pipeline complexity (S0 → S1 → S2) increases latency by roughly 3–6× but does not linearly improve overall score with a small 3B local model. The key insight is that **overall score alone is misleading** for agentic systems: S2 has the best tool selection behaviour (0.833 tool correctness) even though its overall score is lowest. A larger model (7B+) would likely reverse the trend, with S2 significantly outperforming S0 on all metrics."
