# Evaluation Metrics for RAG and Agentic Assistants

RAG systems should be evaluated using more than answer accuracy. A system can produce a correct-looking answer while citing the wrong document, ignoring required tools, or failing to abstain when evidence is missing. Therefore a Level 1 agentic assistant should measure several complementary metrics.

Faithfulness, also called groundedness, measures whether the answer is supported by the cited evidence. A faithful answer should not introduce claims that cannot be found in the retrieved chunks. Citation correctness checks the mechanics and usefulness of citations: the cited chunk should exist, the quoted text should appear in the chunk, and the cited passage should support the answer.

Answer relevance measures whether the assistant addresses the actual user question. A response may be grounded in a document but still irrelevant if it answers a different question. Completeness can also be considered when the expected answer requires multiple concepts or multiple documents.

Tool-call correctness is important for agentic systems. If a question requires knowledge-base evidence, the assistant should call search_kb. If the question asks for arithmetic, it should call calculator. If the question asks for a recent external article, it should call external_search. The trace should log tool name, arguments, success, and observation summary.

Abstention correctness measures whether the system says it does not know when it should. For out-of-scope questions, low retrieval confidence, invalid citations, or adversarial prompts, abstention may be the safest behavior. Finally, practical metrics such as latency, token count, and estimated cost are needed because real deployments must balance quality with speed and price.
