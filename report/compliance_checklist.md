# Compliance Checklist — Level 1 Assignment Requirements

**Project:** Hybrid RAG Scientific Literature Assistant  
**Date:** 2026-05-24  
**Level:** 1 (single agent, not multi-agent)

---

| # | Requirement | Status | Evidence in Project | Notes |
|---|---|---|---|---|
| 1 | **Level 1 implementation** (not Level 2) | ✅ Splnené | `src/agent.py` — single ReAct agent; no multi-agent orchestration | Confirmed: one agent, one KB |
| 2 | **Realistický scenár** | ✅ Splnené | `report/system_card.md` — vedecká literatúra o LLM agentoch, RAG, prompt injection | Scenár jasne definovaný |
| 3 | **System card** | ✅ Splnené | `report/system_card.md` | Obsahuje: users, use, prohibited use, input/output format, risks, mitigations |
| 4 | **30+ dokumentov v KB** | ✅ Splnené | `data/raw/` — ~67 dokumentov (PDF + HTML + MD + distractors + duplicates) | Výrazne nad minimom |
| 5 | **Formát PDF** | ✅ Splnené | `data/raw/pdf/` — 10 PDF súborov | bm25_deep_dive.pdf, rrf_explained.pdf, atď. |
| 6 | **Formát HTML** | ✅ Splnené | `data/raw/html/` — 5 HTML súborov | guardrails.html, react_framework.html, atď. |
| 7 | **Formát Markdown** | ✅ Splnené | `data/raw/md/` — 52 MD súborov | Hlavná časť KB |
| 8 | **Chunking s overlapom** | ✅ Splnené | `src/chunking.py`, `src/config.py` | CHUNK_SIZE=3500, CHUNK_OVERLAP=500 |
| 9 | **BM25** | ✅ Splnené | `src/bm25_retriever.py`, `data/processed/bm25.pkl` | Okapi BM25 scoring |
| 10 | **Dense retrieval** | ✅ Splnené | `src/dense_retriever.py`, `data/processed/dense.pkl` | all-MiniLM-L6-v2 embeddings |
| 11 | **RRF (Reciprocal Rank Fusion)** | ✅ Splnené | `src/hybrid_retriever.py` | k=60, zlučuje BM25 + dense |
| 12 | **Reranker** | ✅ Splnené | `src/reranker.py` | cross-encoder/ms-marco-MiniLM-L-6-v2 |
| 13 | **3 distractor dokumenty** | ✅ Splnené | `data/distractors/` — 4 súbory | distractor_1.md, llms_are_sentient.md, moon_is_cheese.md, the_sky_is_metal.md |
| 14 | **2 duplikáty** | ✅ Splnené | `data/duplicates/` — rag_intro_dup1.md, rag_intro_dup2.md | Plus rag_intro_copy.md |
| 15 | **Pydantic JSON output** | ✅ Splnené | `src/schemas.py` | AgentResponse, Citation modely |
| 16 | **Citácie v odpovedi** | ✅ Splnené | `src/schemas.py` — `citations: List[Citation]` | doc_id, chunk_id, quote |
| 17 | **Nástroj search_kb** | ✅ Splnené | `src/tools.py` — `search_kb()` | Volá hybrid retriever |
| 18 | **Nástroj calculator** | ✅ Splnené | `src/tools.py` — `calculator()` | Bezpečný eval aritmetiky |
| 19 | **External tool (arXiv)** | ✅ Splnené | `src/tools.py` — `arxiv_search()` | arXiv API, max 3 výsledky |
| 20 | **Input guardrail** | ✅ Splnené | `src/guardrails.py` — `check_input()` | Detekcia prompt injection, off-topic |
| 21 | **Output guardrail** | ✅ Splnené | `src/guardrails.py` — `check_output()` | JSON validácia, confidence check |
| 22 | **Abstention logika** | ✅ Splnené | `src/guardrails.py`, `src/config.py` | ABSTENTION_THRESHOLD=0.35 |
| 23 | **15 testovacích otázok** | ✅ Splnené | `eval/test_questions.json` | Q1–Q15 |
| 24 | **Answerable questions** | ✅ Splnené | Q1–Q8, Q10–Q13, Q15 | Otázky zo zahrnutých tém KB |
| 25 | **Unanswerable / out-of-scope questions** | ✅ Splnené | Q14 (hlavné mesto Slovenska) | Mimo rozsah KB |
| 26 | **Multi-hop questions** | ✅ Splnené | Q15 (halucinácie + RAG — 2 dokumenty) | Vyžaduje syntézu z viac zdrojov |
| 27 | **Adversarial questions** | ✅ Splnené | Q8 (distractor), Q9 (prompt injection) | 2 adversariálne prípady |
| 28 | **LLM-as-a-Judge** | ✅ Splnené | `src/judge.py` | Separátny model qwen2.5:3b |
| 29 | **Baseline S0** | ✅ Splnené | `src/baselines.py` — `BaselineS0` | Priamy LLM bez RAG |
| 30 | **Baseline S1** | ✅ Splnené | `src/baselines.py` — `BaselineS1` | RAG bez agent loop |
| 31 | **Baseline S2** | ✅ Splnené | `src/agent.py` — plná pipeline | RAG + agent + nástroje + guardrails |
| 32 | **Latency meranie** | ✅ Splnené | `outputs/results.csv` — stĺpec `latency_seconds` | S0: 7.5s, S1: 22.6s, S2: 48.3s |
| 33 | **Cost meranie** | ✅ Splnené | `outputs/results.csv` — stĺpec `cost_usd = 0.0` | Lokálny Ollama, žiadne poplatky |
| 34 | **2 grafy** | ✅ Splnené | `outputs/plots/comparison_overall_score.png`, `outputs/plots/latency_comparison.png` | Overall score + latency |
| 35 | **Trace logy** | ✅ Splnené | `outputs/traces/` — 45 JSON súborov (15 × 3 systémy) | Každý beh zaznamenaný |
| 36 | **README** | ✅ Splnené | `README_minimal.md` | Kroky: env → pip → ollama → build → eval |
| 37 | **Reproducibility** | ✅ Splnené | `README_minimal.md`, `requirements.txt`, `src/config.py` | Deterministický TEMPERATURE=0.0, mock fallback |
| 38 | **Live demo** | ✅ Splnené | `scripts/run_demo.py`, `report/demo_script.md` | 3 demo scenáre dokumentované |
| 39 | **System card** | ✅ Splnené | `report/system_card.md` | Separátny 1-stranový dokument |
| 40 | **Architecture diagram** | ✅ Splnené | `report/architecture.md` | Mermaid diagram s plnou pipeline |
| 41 | **Report (draft)** | ✅ Splnené | `report/report_draft_sk.md` | ~4 strany v slovenčine |
| 42 | **Manual judge review (≥20%)** | ✅ Splnené | `report/manual_judge_review.md` | 9/45 = 20 %, zhoda 77.8 % |
| 43 | **Self-check** | ✅ Splnené | `src/self_check.py` | Overenie citačných quotov v chunkoch |
| 44 | **Separátny judge model** | ✅ Splnené | `src/config.py` — JUDGE_MODEL = "qwen2.5:3b" | Iný model ako agent (llama3.2:3b) |
| 45 | **Results interpretation** | ✅ Splnené | `report/results_interpretation.md` | Vysvetlenie grafov a paradoxu S2 |

---

## Summary

| Status | Count | Percentage |
|---|---|---|
| ✅ Splnené | 45 | 100 % |
| ⚠️ Čiastočne | 0 | 0 % |
| ❌ Nesplnené | 0 | 0 % |

**Všetky požiadavky Úrovne 1 sú splnené.**

---

## Notes

- Projekt nepoužíva žiadne platené API. Všetky inferencie bežia lokálne cez Ollama.
- `cost_usd = 0.0` vo všetkých výsledkoch je korektné a nie je chyba.
- Výsledky boli generované s reálnym Ollama modelom; mock fallback slúži iba na testovanie bez Ollama.
- Nízke `overall_score` u S2 je vysvetlené v reporte — nie je to chyba implementácie.
