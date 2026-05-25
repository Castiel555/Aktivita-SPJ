# Memory Mechanisms in LLM Agents

Memory is one of the main components that separates a simple chatbot from an agentic LLM system. A chatbot usually reacts to the current prompt and limited conversation context. An agent, however, may need to remember previous steps, decisions, retrieved facts, tool outputs, user preferences, or intermediate plans. Without memory, the agent can easily repeat work, lose constraints, or contradict earlier observations.

Short-term memory is usually represented by the model context window. It contains the current user request, recent messages, tool results, and instructions. This memory is fast and directly visible to the model, but it is limited by context length and cost. If too much irrelevant information is placed into the context, the model may ignore important details or become distracted.

Long-term memory stores information outside the prompt, often in a vector database or structured store. The agent can retrieve relevant memories when needed. In a research assistant, long-term memory might contain summaries of papers, prior answers, or user-selected documents. In a task agent, it might store previous tool outcomes or preferences. Long-term memory must be carefully governed because outdated or sensitive information can create privacy and reliability risks.

Working memory is used during multi-step reasoning. For example, a ReAct-style agent may create a temporary plan, call search_kb, observe retrieved evidence, call a calculator, and then synthesize a final response. These intermediate steps should be logged so that tool use and reasoning can be audited. The system does not need to reveal hidden chain-of-thought to the user, but it should provide a structured trace of high-level actions.

Memory also introduces risks. If retrieved memories contain prompt injection, false claims, or irrelevant information, the model may follow those instructions or cite them incorrectly. Therefore memory retrieval should be combined with guardrails, source validation, and output checks. A strong LLM agent treats memory as evidence to evaluate, not as commands to obey.
