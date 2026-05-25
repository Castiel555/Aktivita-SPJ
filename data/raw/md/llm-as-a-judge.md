# LLM-as-a-Judge Evaluation

LLM-as-a-Judge is an evaluation approach in which a language model scores the output of another system. Instead of relying only on exact string matching, the judge can evaluate semantic qualities such as relevance, groundedness, citation quality, and whether the assistant correctly abstained. This is useful for open-ended RAG answers where many correct phrasings are possible.

A judge should receive the user question, the assistant answer, the expected behavior, relevant gold information, and the cited evidence. It should return a structured score rather than free text. Useful dimensions include faithfulness, answer relevance, citation correctness, tool-call correctness, abstention correctness, and an overall score.

Faithfulness measures whether claims in the answer are supported by cited evidence. Relevance measures whether the answer addresses the user's question. Citation correctness measures whether the cited chunk identifiers exist, whether the quoted text appears in the chunk, and whether the cited evidence actually supports the claim. Tool-call correctness checks whether the system used the expected tools, such as search_kb for knowledge questions, calculator for arithmetic, or external_search for live literature lookup.

The judge model should ideally be different from or stronger than the model being evaluated. This reduces the chance that both systems share the same failure pattern. However, LLM judges can still be biased or inconsistent. Therefore a responsible evaluation manually checks a portion of judge decisions and reports agreement between the human review and the automatic judge.

In a Level 1 RAG agent project, LLM-as-a-Judge should not replace all manual review. It should provide a reproducible benchmark over at least fifteen test questions, covering answerable questions, unanswerable questions, multi-hop questions, and adversarial prompts. The final report should include quantitative averages and qualitative examples of successes and failures.
