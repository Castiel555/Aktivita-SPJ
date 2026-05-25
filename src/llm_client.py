"""Small local LLM wrapper used by the project.

Default backend: Ollama running locally on http://localhost:11434.
This file intentionally does not use paid APIs. If Ollama is not available,
a deterministic mock fallback can return simple JSON so that the pipeline
can still be tested without any billing.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

import requests

from .config import OLLAMA_BASE_URL, TEMPERATURE, USE_MOCK_LLM_FALLBACK


class LocalLLMError(RuntimeError):
    pass


class LocalLLMClient:
    """Chat-completion style wrapper for local Ollama models."""

    def __init__(self, base_url: str = OLLAMA_BASE_URL, allow_mock_fallback: bool = USE_MOCK_LLM_FALLBACK):
        self.base_url = base_url.rstrip("/")
        self.allow_mock_fallback = allow_mock_fallback

    def chat_json(self, model: str, messages: List[Dict[str, str]], temperature: float = TEMPERATURE) -> Dict[str, Any]:
        """Return a JSON object from a local Ollama chat request.

        Ollama supports JSON mode with ``format: "json"``. If the request fails
        and mock fallback is enabled, this returns a deterministic JSON object
        suitable for demo/evaluation plumbing. The mock is not meant to replace
        real model results in the report; it only prevents paid API calls.
        """
        try:
            content = self._ollama_chat(model=model, messages=messages, temperature=temperature, json_mode=True)
            return self._parse_json(content)
        except Exception as exc:
            if not self.allow_mock_fallback:
                raise LocalLLMError(f"Local Ollama call failed: {exc}") from exc
            return self._mock_json(messages)

    def _ollama_chat(self, model: str, messages: List[Dict[str, str]], temperature: float, json_mode: bool) -> str:
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if json_mode:
            payload["format"] = "json"

        response = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=180)
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "")

    def _parse_json(self, content: str) -> Dict[str, Any]:
        content = (content or "").strip()
        if not content:
            raise ValueError("Empty model response")
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Best-effort extraction if the model wrapped JSON in text.
            match = re.search(r"\{.*\}", content, flags=re.DOTALL)
            if not match:
                raise
            return json.loads(match.group(0))

    def _mock_json(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        all_text = "\n".join(m.get("content", "") for m in messages)
        last_user = next((m.get("content", "") for m in reversed(messages) if m.get("role") == "user"), "")
        lower = all_text.lower()

        # Judge fallback: return plausible JSON metrics.
        if "return json" in lower and "faithfulness" in lower and "citation_correctness" in lower:
            should_abstain = "should abstain: true" in lower
            abstained = "abstained: true" in lower
            abstention_correctness = 1.0 if should_abstain == abstained else 0.0
            has_citation_text = "original_chunk_text" in lower and "text not found" not in lower
            faithfulness = 0.8 if has_citation_text and not abstained else (0.9 if abstained and should_abstain else 0.4)
            relevance = 0.7 if not abstained else (0.8 if should_abstain else 0.2)
            citation_correctness = 0.8 if has_citation_text else (1.0 if abstained else 0.3)
            tool_correctness = 0.7
            overall = round((faithfulness + relevance + citation_correctness + tool_correctness + abstention_correctness) / 5, 3)
            return {
                "faithfulness": faithfulness,
                "relevance": relevance,
                "citation_correctness": citation_correctness,
                "tool_correctness": tool_correctness,
                "abstention_correctness": abstention_correctness,
                "overall_score": overall,
                "comments": "Local mock judge fallback used because Ollama was unavailable."
            }

        # Baseline S0 fallback: no tools, no citations.
        if "baseline s0" in lower or "pure llm without retrieval" in lower:
            return {
                "answer": "S0 has no retrieval evidence, so this baseline cannot provide a grounded answer.",
                "confidence": 0.2,
                "abstained": True,
            }

        # S1 simple RAG fallback. It receives context directly but no tool calls.
        if "context:" in lower and "answer in json format" in lower:
            chunk_match = re.search(r"Chunk\s+([^:\n]+):\s*\n(.+?)(?:\n\nChunk\s+|\n\nQuestion:|$)", all_text, flags=re.DOTALL)
            if chunk_match:
                chunk_id = chunk_match.group(1).strip()
                text = chunk_match.group(2).strip()
                quote = self._make_quote(text)
                return {
                    "answer": f"Based on the retrieved context, the answer is supported by chunk {chunk_id}.",
                    "citations": [{"doc_id": chunk_id.rsplit("_", 1)[0], "chunk_id": chunk_id, "quote": quote, "source_path": None, "page_number": None}],
                    "confidence": 0.65,
                    "abstained": False,
                }
            return {"answer": "No useful context was available.", "citations": [], "confidence": 0.1, "abstained": True}

        # Agent tool decision before observations.
        observations = [m.get("content", "") for m in messages if m.get("content", "").startswith("Observation:")]
        if not observations:
            q = last_user.lower()
            if any(word in q for word in ["calculate", "sum", "average", "mean", "add", "subtract", "multiply", "divide"]):
                expression = self._extract_expression(last_user)
                return {"tool_call": {"name": "calculator", "arguments": {"expression": expression}}}
            if "arxiv" in q or "recent" in q or "paper" in q:
                return {"tool_call": {"name": "external_search", "arguments": {"query": last_user}}}
            return {"tool_call": {"name": "search_kb", "arguments": {"query": last_user}}}

        # Agent final response after an observation.
        observation = observations[-1].replace("Observation:", "", 1).strip()
        if observation.startswith("Result:"):
            return {
                "answer": observation,
                "citations": [],
                "confidence": 0.9,
                "abstained": False,
            }

        try:
            data = json.loads(observation)
            if isinstance(data, list) and data:
                first = data[0]
                if isinstance(first, dict) and "text" in first and "chunk_id" in first:
                    quote = self._make_quote(first.get("text", ""))
                    return {
                        "answer": "Based on the retrieved knowledge base, the topic is answered using the cited evidence. This response was generated by the local mock fallback; for final evaluation, run Ollama.",
                        "citations": [{
                            "doc_id": first.get("doc_id", "unknown"),
                            "chunk_id": first.get("chunk_id", "unknown"),
                            "quote": quote,
                            "source_path": first.get("source_path"),
                            "page_number": first.get("page_number"),
                        }],
                        "confidence": 0.7,
                        "abstained": False,
                    }
                if isinstance(first, dict) and "title" in first:
                    title = first.get("title", "a retrieved paper")
                    url = first.get("url", "")
                    return {
                        "answer": f"The external search returned a relevant result: {title}. {url}",
                        "citations": [],
                        "confidence": 0.65,
                        "abstained": False,
                    }
        except Exception:
            pass

        return {
            "answer": "I don't know based on the available local evidence.",
            "citations": [],
            "confidence": 0.0,
            "abstained": True,
        }

    def _make_quote(self, text: str, max_chars: int = 180) -> str:
        clean = " ".join((text or "").split())
        if not clean:
            return ""
        if len(clean) <= max_chars:
            return clean
        # Use exact prefix from the normalized text. Self-check is case-insensitive but expects substring.
        return clean[:max_chars].rstrip()

    def _extract_expression(self, question: str) -> str:
        nums = re.findall(r"-?\d+(?:\.\d+)?", question)
        q = question.lower()
        if len(nums) >= 2:
            if any(w in q for w in ["sum", "add", "plus"]):
                return "+".join(nums)
            if any(w in q for w in ["subtract", "minus"]):
                return f"{nums[0]}-{nums[1]}"
            if any(w in q for w in ["multiply", "times"]):
                return "*".join(nums)
            if any(w in q for w in ["divide"]):
                return f"{nums[0]}/{nums[1]}"
        return question
