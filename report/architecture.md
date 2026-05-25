# System Architecture — Level 1 Scientific Literature Assistant

## Overview

The system implements a single ReAct-style agent augmented with hybrid RAG retrieval, three callable tools, input/output guardrails, self-check, and LLM-as-a-Judge evaluation. All components run locally via Ollama; no paid API is required.

---

## Architecture Diagram

```mermaid
flowchart TD
    U([👤 User Question]) --> IG[Input Guardrail\nprompt injection / off-topic check]
    IG -->|blocked| BLOCK([⛔ Reject / Abstain])
    IG -->|passed| AGENT

    subgraph AGENT[🤖 ReAct Agent Loop — llama3.2:3b]
        THINK[Thought: analyse question] --> ACT[Action: choose tool]
        ACT --> OBS[Observation: tool result]
        OBS --> THINK
        ACT -->|done| GEN[Generate answer]
    end

    ACT -->|search_kb| HYB
    ACT -->|calculator| CALC([🔢 Calculator Tool])
    ACT -->|external_search| EXT([🌐 arXiv Search Tool])

    subgraph HYB[🔍 Hybrid Retrieval Pipeline]
        BM25[BM25 Sparse Retrieval] --> RRF
        DENSE[Dense Retrieval\nall-MiniLM-L6-v2] --> RRF
        RRF[⚗️ Reciprocal Rank Fusion\nk=60] --> RERANK[Cross-Encoder Reranker\nms-marco-MiniLM-L-6-v2]
        RERANK --> TOPK[Top-K Chunks\nk=3]
    end

    TOPK --> OBS
    CALC --> OBS
    EXT --> OBS

    GEN --> SC[Self-Check\ncitation quote verification]
    SC --> OG[Output Guardrail\nJSON schema · confidence · abstention]
    OG -->|abstain| ABS([🚫 Abstained Response])
    OG -->|pass| JSON([✅ Structured JSON Answer\nPydantic-validated])

    JSON --> JUDGE[LLM-as-a-Judge\nqwen2.5:3b]
    JSON --> TRACE[📝 Trace Logger\nJSON trace file]
    JUDGE --> SCORE([📊 Evaluation Scores\nfaithfulness · relevance · citations\ntool_correctness · abstention])
```

---

## Component Descriptions

### Input Guardrail (`src/guardrails.py`)

Checks the incoming question for:
- Known prompt injection patterns (e.g. "ignore previous instructions").
- Out-of-domain requests (e.g. geography, cooking, personal advice).
- Potentially harmful or adversarial phrasing.

Blocked queries receive an immediate rejection before reaching the agent.

### ReAct Agent Loop (`src/agent.py`)

Implements a Thought → Action → Observation loop using `llama3.2:3b` via Ollama. Maximum iterations: 6. At each step the agent decides which tool (if any) to invoke, observes the result, and continues reasoning until it produces a final answer.

### Tools (`src/tools.py`)

| Tool | Description |
|---|---|
| `search_kb` | Invokes the hybrid retrieval pipeline over the local knowledge base |
| `calculator` | Evaluates safe arithmetic expressions using Python `eval` with sandboxing |
| `arxiv_search` | Queries the arXiv API for recent papers (max 3 results) |

### Hybrid Retrieval (`src/hybrid_retriever.py`)

1. **BM25** (`src/bm25_retriever.py`): Sparse keyword-based retrieval using Okapi BM25 scoring.
2. **Dense Retrieval** (`src/dense_retriever.py`): Semantic similarity search using `sentence-transformers/all-MiniLM-L6-v2` embeddings stored in a local FAISS-like structure.
3. **RRF** (Reciprocal Rank Fusion, k=60): Merges ranked lists from BM25 and dense retrieval into a single re-ranked list.
4. **Cross-Encoder Reranker** (`src/reranker.py`): Applies `cross-encoder/ms-marco-MiniLM-L-6-v2` to the top candidates and returns the final top-3 chunks.

### Self-Check (`src/self_check.py`)

After the agent generates an answer, self-check verifies that each citation quote string actually appears in the retrieved chunks. Citations that cannot be verified are removed from the final output.

### Output Guardrail (`src/guardrails.py`)

- Validates the Pydantic JSON schema (`src/schemas.py`).
- Checks that confidence score is above the abstention threshold (0.35).
- Enforces abstention for unanswerable or off-topic questions.

### Structured JSON Output (`src/schemas.py`)

Uses Pydantic `BaseModel` to enforce the output contract:

```python
class AgentResponse(BaseModel):
    answer: str
    citations: List[Citation]
    confidence: float  # 0.0–1.0
    tools_used: List[str]
    abstained: bool
    abstain_reason: Optional[str]
```

### LLM-as-a-Judge (`src/judge.py`)

A separate model (`qwen2.5:3b`) evaluates each answer across five dimensions:

| Metric | Description |
|---|---|
| `faithfulness` | Is the answer grounded in the retrieved chunks? |
| `relevance` | Does the answer address the question? |
| `citation_correctness` | Are citations accurate and present? |
| `tool_correctness` | Were the right tools called? |
| `abstention_correctness` | Was abstention used correctly? |

The judge model is intentionally different from the agent model to reduce self-evaluation bias.

### Trace Logger (`src/logging_utils.py`)

Writes a JSON trace file to `outputs/traces/` for every evaluation run, capturing: timestamp, system, question ID, tool calls, retrieved chunks, raw answer, judge scores, and latency.

---

## Baseline Systems

| System | Description |
|---|---|
| S0 | Direct LLM call without RAG or tools; used as naive baseline |
| S1 | RAG with hybrid retrieval; no ReAct agent loop |
| S2 | Full pipeline: hybrid RAG + ReAct agent + all tools + guardrails + self-check |

---

## Knowledge Base

- **~67 documents** across three formats: PDF, HTML, Markdown.
- **3 distractor documents** (intentionally false/misleading content).
- **2 duplicate groups** (near-duplicate RAG introduction files).
- **Chunking:** `CHUNK_SIZE=3500 chars`, `CHUNK_OVERLAP=500 chars` (~800 / ~120 tokens).
- **Topics:** RAG, LLM agents, memory, prompt injection, evaluation, hybrid search, structured outputs.
