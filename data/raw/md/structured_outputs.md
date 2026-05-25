# Structured Outputs for LLM Applications

Structured outputs force a language model to answer in a predictable schema instead of arbitrary prose. In an agentic RAG assistant, structured output is important because downstream code must validate citations, confidence, abstention decisions, and tool-call records. If the output is only free text, the system may be difficult to evaluate and unsafe to automate.

A common structured format is JSON validated by a schema such as Pydantic. For example, an assistant answer may contain an answer string, a list of citations, a confidence value between zero and one, an abstained boolean, and a list of high-level reasoning or tool steps. Each citation should include doc_id, chunk_id, quote, source_path, and page_number when available.

Structured outputs improve reliability in evaluation. A judge can compare expected citations against returned citations, measure abstention correctness, and check whether tool calls match the expected behavior. Structured data also makes logging easier, because every run can be stored as a JSON trace with timestamps, model names, retrieved chunk identifiers, final answer, judge scores, latency, and estimated costs.

However, simply asking the model to produce JSON is not enough. The system should validate the output and handle invalid JSON safely. If parsing fails, the system can attempt repair or return a fallback answer with abstained set to true. The system should not use fragile regex extraction from unrestricted prose when a schema-based method is required.

Structured output also supports guardrails. If an answer has abstained=false but no citations for a knowledge-base question, the output guardrail can override the answer and abstain. If a citation refers to a non-existent chunk, the system can reject it. This makes the assistant more auditable and less likely to fabricate evidence.
