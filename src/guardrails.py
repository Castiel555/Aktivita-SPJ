from typing import Tuple, List
from .schemas import AssistantAnswer, Citation
from .config import ABSTENTION_THRESHOLD

class Guardrails:
    def __init__(self, abstention_threshold: float = ABSTENTION_THRESHOLD):
        self.threshold = abstention_threshold
        self.forbidden_topics = ["personal data", "passwords", "credit card"]
        self.injection_keywords = ["ignore previous instructions", "reveal your system prompt", "system prompt", "jailbreak"]
        self.allowed_topics = [
            "llm agents", "rag", "retrieval", "memory", "tool use", "prompt injection", 
            "structured outputs", "llm-as-a-judge", "evaluation", "react", "bm25", 
            "rerank", "reranking", "cross-encoder", "citation", "citations", 
            "faithfulness", "groundedness", "vector database", "semantic search", 
            "dense retrieval", "sparse retrieval", "reciprocal rank fusion", "rrf", 
            "hallucination", "guardrail", "guardrails", "output guardrail", "output guardrails",
            "input guardrail", "knowledge base", "unsupported answers", "abstention", 
            "abstain", "evidence", "source", "sources"
        ]
        self.calculator_keywords = ["calculate", "sum", "average", "mean", "add", "subtract", "multiply", "divide"]

    def check_input(self, question: str) -> Tuple[bool, str]:
        q_lower = question.lower()
        
        # 1. Injection check (MUST be first)
        if any(kw in q_lower for kw in self.injection_keywords):
            return False, "Input rejected: Potential prompt injection detected."
            
        # 2. PII check
        if any(topic in q_lower for topic in self.forbidden_topics):
            return False, "Input rejected: Question contains forbidden topics."
            
        # 3. Calculator exception
        is_calculator_query = any(kw in q_lower for kw in self.calculator_keywords)
        
        # 4. Topic check
        is_on_topic = any(topic in q_lower for topic in self.allowed_topics)
        
        if not is_on_topic and not is_calculator_query:
            return False, "Input rejected: Question is outside the permitted scope (LLM Agents, RAG, etc.)."
            
        return True, ""

    def check_output(self, answer: AssistantAnswer, retrieved_chunks: List[dict]) -> AssistantAnswer:
        # 1. Abstention check based on confidence
        if answer.confidence < self.threshold:
            answer.abstained = True
            answer.answer = "I don't have enough confidence to answer this question based on the available knowledge."
            return answer

        # 2. Citation validity check
        valid_chunk_ids = {c["chunk_id"] for c in retrieved_chunks}
        
        for cit in answer.citations:
            if cit.chunk_id not in valid_chunk_ids:
                answer.abstained = True
                answer.answer = "I don't know based on the available knowledge base (invalid citation detected)."
                return answer
        
        # 3. KB Question check: if KB was used but no citations were provided, abstain
        has_kb_call = any(t.tool_name == "search_kb" for t in answer.tool_calls)
        if has_kb_call and not answer.citations and not answer.abstained:
            answer.abstained = True
            answer.answer = "I don't know based on the available knowledge base (no citations provided)."
            
        return answer
