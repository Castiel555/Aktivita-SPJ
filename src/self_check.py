from typing import List, Dict, Any
from .schemas import AssistantAnswer

class SelfChecker:
    def __init__(self):
        pass

    def check(self, answer: AssistantAnswer, retrieved_chunks: List[Dict[str, Any]]) -> AssistantAnswer:
        if answer.abstained:
            return answer
            
        chunk_map = {c["chunk_id"]: c["text"] for c in retrieved_chunks}
        
        valid_citations = []
        for cit in answer.citations:
            if cit.chunk_id in chunk_map:
                # Quote verification: Is the quote actually in the chunk?
                if cit.quote.lower() in chunk_map[cit.chunk_id].lower():
                    valid_citations.append(cit)
                else:
                    # Quote mismatch - hallucination detected
                    answer.reasoning_trace.append(f"Self-check: Citation {cit.chunk_id} rejected due to quote mismatch.")
            else:
                answer.reasoning_trace.append(f"Self-check: Citation {cit.chunk_id} rejected as it doesn't exist in retrieved context.")
            
        answer.citations = valid_citations
        
        # If the agent had citations but none were valid, abstain
        if not answer.citations and not answer.abstained:
            # We only abstain if it was a KB question (has search_kb tool call)
            has_kb_call = any(t.tool_name == "search_kb" for t in answer.tool_calls)
            if has_kb_call:
                answer.abstained = True
                answer.answer = "I don't know based on the available knowledge base (self-check failed)."
            
        return answer
