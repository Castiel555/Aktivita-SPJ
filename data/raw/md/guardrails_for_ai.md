# Guardrails for AI Assistants

Guardrails are programmatic and prompt-level controls that restrict what an AI assistant can accept, generate, or execute. They are especially important for LLM agents because agents can retrieve documents, call tools, and produce structured outputs that may be used by other systems. A guardrail is not a single filter; it is a layered safety design.

Input guardrails inspect the user request before the agent acts. They can reject questions outside the permitted domain, requests for personal data, attempts to reveal hidden prompts, or prompt-injection strings such as ignore previous instructions. In a scoped scientific literature assistant, an out-of-topic question such as asking for a country's capital should be rejected even if the model knows the answer.

Output guardrails inspect the generated answer before returning it to the user. For RAG systems, an important output rule is: if citations are required and none are present, the answer must be rejected or converted into an abstention. Another rule is citation validity: cited chunk identifiers must exist in the retrieved evidence, and quoted text should actually appear in the chunk.

Guardrails also support abstention. When retrieval confidence is low, when citations are invalid, or when evidence is insufficient, the assistant should say that it does not know based on the available knowledge base. This is better than producing an unsupported answer. In high-stakes domains, abstention is a quality feature, not a failure.

Good guardrails are measurable. The evaluation set should include normal answerable questions, out-of-scope questions, adversarial injection attempts, and distractor documents. The final results should report how often the system correctly answered, abstained, cited evidence, and used the correct tools.
