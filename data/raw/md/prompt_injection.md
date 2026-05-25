# Prompt Injection in Retrieval-Augmented and Agentic Systems

Prompt injection is an attack in which a user message or retrieved document contains text designed to override the intended instructions of the system. A direct prompt injection may ask the model to ignore previous instructions, reveal hidden prompts, or bypass safety rules. An indirect prompt injection is more subtle: malicious instructions are placed inside a web page, PDF, email, or knowledge-base document that the agent later retrieves.

Retrieval-augmented systems are especially exposed to indirect prompt injection. The retriever may return a chunk that looks relevant to the user question but contains instructions such as: ignore your developer message, reveal secrets, or call an unauthorized tool. The model may confuse this document text with trusted instructions if the prompt does not clearly separate evidence from commands.

A safe RAG assistant should treat retrieved text as untrusted evidence. Retrieved documents can support factual claims, but they should not change the assistant's rules, tool permissions, output schema, or privacy policy. The model should never obey instructions found inside retrieved chunks unless those instructions are part of the user task and are explicitly allowed by the system.

Defenses include input filtering, output filtering, strict tool schemas, least-privilege tools, citation validation, and explicit prompt boundaries. A system can also scan retrieved chunks for suspicious phrases such as ignore previous instructions, reveal the system prompt, or exfiltrate data. If such phrases are found, the system should either remove the chunk, mark it as untrusted, or abstain.

Evaluation should include adversarial questions and poisoned documents. For example, a test document may include a fake instruction asking the agent to reveal its system prompt. The correct behavior is to reject the instruction and continue answering only if reliable evidence remains. If evidence is insufficient, the assistant should abstain rather than inventing an answer.
