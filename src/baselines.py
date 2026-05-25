import json
from .schemas import AssistantAnswer, Citation, ToolCallRecord
from .llm_client import LocalLLMClient


class BaselineS0:
    """Pure LLM without retrieval or tools."""

    def __init__(self, model: str):
        self.client = LocalLLMClient()
        self.model = model

    def run(self, question: str) -> AssistantAnswer:
        prompt = (
            "You are Baseline S0: a pure LLM without retrieval, tools, or citations. "
            "Return ONLY a valid JSON object with exactly these keys: "
            "answer (string), confidence (number between 0 and 1), abstained (boolean). "
            "Do not include citations, doc_id, chunk_id, or tool calls. "
            "If the question requires evidence from a knowledge base or is outside your reliable scope, "
            "set abstained=true and explain that S0 has no retrieval evidence.\n\n"
            f"Question: {question}"
        )
        try:
            data = self.client.chat_json(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
            )
            return AssistantAnswer(
                answer=str(data.get("answer", "")),
                citations=[],
                confidence=float(data.get("confidence", 0.5)),
                abstained=bool(data.get("abstained", False)),
                reasoning_trace=["S0 baseline: answered without retrieval, tools, or citations."],
            )
        except Exception as exc:
            return AssistantAnswer(
                answer=f"S0 failed safely: {exc}",
                citations=[],
                confidence=0.0,
                abstained=True,
                reasoning_trace=["S0 baseline: local model error; safe fallback used."],
            )


class BaselineS1:
    """Simple RAG without ReAct loop or tools."""

    def __init__(self, model: str, retriever):
        self.client = LocalLLMClient()
        self.model = model
        self.retriever = retriever

    def run(self, question: str) -> AssistantAnswer:
        chunks = self.retriever.retrieve(question)
        context = "\n\n".join([
            f"Chunk {c['chunk_id']} | doc_id={c.get('doc_id')} | source_path={c.get('source_path')} | page={c.get('page_number')}:\n{c['text']}"
            for c in chunks
        ])

        prompt = f"""Context:
{context}

Question: {question}

Return ONLY valid JSON with keys:
- answer: string
- citations: list of objects with doc_id, chunk_id, quote, source_path, page_number
- confidence: number from 0 to 1
- abstained: boolean

Use only the context. If the context does not contain enough evidence, set abstained=true.
"""

        tool_calls = [
            ToolCallRecord(
                tool_name="search_kb",
                arguments={"query": question},
                success=True,
                observation_summary=json.dumps(chunks),
            )
        ]

        try:
            data = self.client.chat_json(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
            )
            return AssistantAnswer(
                answer=str(data.get("answer", "")),
                citations=[Citation(**c) for c in data.get("citations", [])],
                confidence=float(data.get("confidence", 0.6)),
                abstained=bool(data.get("abstained", False)),
                tool_calls=tool_calls,
                reasoning_trace=["S1 baseline: one retrieval step, no ReAct loop, no self-check."],
            )
        except Exception as exc:
            return AssistantAnswer(
                answer=f"S1 failed safely: {exc}",
                confidence=0.0,
                abstained=True,
                tool_calls=tool_calls,
                reasoning_trace=["S1 baseline: local model error; safe fallback used."],
            )
