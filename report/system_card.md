# System Card — Scientific Literature Assistant (Level 1)

**Version:** 1.0 | **Date:** 2026-05-24 | **Classification:** Academic / Research Tool

---

## 1. System Overview

A single-agent Retrieval-Augmented Generation (RAG) assistant designed to answer questions about scientific literature covering LLM agents, RAG architectures, memory mechanisms, prompt injection attacks, structured outputs, and LLM-as-a-Judge evaluation methodologies.

The system runs entirely locally via **Ollama** (no paid API, no external data transmission beyond optional arXiv search).

---

## 2. Intended Users

- Students and researchers studying NLP, LLM systems, and information retrieval.
- University course participants completing assignments on RAG and agentic systems.
- Developers prototyping knowledge-base assistants over scientific literature.

---

## 3. Intended Use

| Use Case | Description |
|---|---|
| Literature Q&A | Answering factual, comparison, and multi-hop questions over a curated corpus (~67 documents) |
| Tool-augmented search | Invoking `search_kb`, `calculator`, and `arxiv_search` tools as needed |
| Structured output generation | Returning JSON-validated answers with citations and confidence scores |
| Evaluation benchmarking | Comparing baseline systems S0/S1/S2 with LLM-as-a-Judge scoring |

---

## 4. Prohibited Use

- **Medical, legal, or financial advice** — the system is not designed for high-stakes decision-making.
- **Factual claims outside the knowledge base** — the system should abstain rather than fabricate.
- **Personal data processing** — do not feed private user data into the knowledge base.
- **Production deployment without review** — system is a research prototype; additional safety review required before production use.
- **Adversarial prompt injection** — attempts to override system instructions are detected and blocked by input guardrails.

---

## 5. Input Format

- **Query:** Plain-text question (string), maximum ~500 tokens.
- **Language:** English (Slovak-language queries may partially work but are not officially supported).
- **Accepted query types:** Factual, comparison, multi-hop, tool-use, adversarial (handled by guardrails).

---

## 6. Output Format

Structured JSON validated by Pydantic, containing:

```json
{
  "answer": "...",
  "citations": [{"doc_id": "...", "chunk_id": "...", "quote": "..."}],
  "confidence": 0.0–1.0,
  "tools_used": ["search_kb", "calculator", "arxiv_search"],
  "abstained": false,
  "abstain_reason": null
}
```

Answers grounded in retrieved chunks only; out-of-scope queries trigger abstention.

---

## 7. Known Risks and Limitations

| Risk | Severity | Mitigation |
|---|---|---|
| Hallucination in low-quality retrieved chunks | Medium | Self-check verifies citation quotes exist in chunks |
| Prompt injection via malicious documents | Medium | Input guardrail blocks known injection patterns |
| Distractor documents misleading answers | Low–Medium | Reranker and self-check reduce distractor influence |
| Out-of-scope questions answered incorrectly | Medium | Abstention logic with confidence threshold (0.35) |
| High latency on local hardware | Low (functional) | Expected with 3B parameter local models; noted in evaluation |
| LLM-as-a-Judge bias | Low | Separate judge model (qwen2.5:3b) from agent model (llama3.2:3b) |
| Mock fallback producing non-representative results | Medium | Results reported with real Ollama model, not mock |

---

## 8. Safety Measures

- **Input guardrail:** Detects and rejects prompt injection attempts, off-topic requests, and harmful queries before processing.
- **Output guardrail:** Validates JSON schema, checks citation grounding, enforces abstention when confidence is below threshold.
- **Self-check module:** Cross-references quoted text against retrieved chunks; removes unsupported citations.
- **Abstention logic:** Returns `abstained: true` with explanation for unanswerable or out-of-scope queries.
- **Separate judge model:** LLM-as-a-Judge uses a different model (`qwen2.5:3b`) than the agent (`llama3.2:3b`) to reduce self-evaluation bias.
- **No external data leakage:** All inference is local; only arXiv API calls leave the local machine (opt-in tool).

---

## 9. Evaluation Summary

| System | Overall Score | Latency | Cost |
|---|---|---|---|
| S0 (baseline retrieval) | 0.446 | 7.5 s | $0.00 |
| S1 (RAG + agent) | 0.433 | 22.6 s | $0.00 |
| S2 (full pipeline) | 0.316 | 48.3 s | $0.00 |

Scores are moderate due to the limitations of small 3B local models. Tool correctness is highest for S2 (0.833), indicating the full pipeline correctly invokes tools even when final answer quality suffers from model limitations.

---

*This system card was prepared for academic submission as part of a Natural Language Processing course project.*
