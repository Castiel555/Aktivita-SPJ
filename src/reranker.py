from sentence_transformers import CrossEncoder
from typing import List, Dict, Any
from .config import RERANKER_MODEL_NAME, RERANK_TOP_K

class Reranker:
    def __init__(self, model_name: str = RERANKER_MODEL_NAME):
        try:
            self.model = CrossEncoder(model_name)
            self.available = True
        except Exception as e:
            print(f"Warning: Reranker model failed to load: {e}. Falling back to RRF order.")
            self.available = False

    def rerank(self, query: str, chunks: List[Dict[str, Any]], top_k: int = RERANK_TOP_K) -> List[Dict[str, Any]]:
        if not self.available or not chunks:
            return chunks[:top_k]
            
        pairs = [[query, chunk["text"]] for chunk in chunks]
        scores = self.model.predict(pairs)
        
        for i, score in enumerate(scores):
            chunks[i]["rerank_score"] = float(score)
            
        sorted_chunks = sorted(chunks, key=lambda x: x.get("rerank_score", 0), reverse=True)
        return sorted_chunks[:top_k]
