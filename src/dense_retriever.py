import numpy as np
from typing import List, Dict, Any
from .embeddings import EmbeddingModel

class DenseRetriever:
    def __init__(self, chunks: List[Dict[str, Any]], embedding_model: EmbeddingModel):
        self.chunks = chunks
        self.embedding_model = embedding_model
        self.corpus_embeddings = self.embedding_model.encode([c["text"] for c in chunks])

    def get_scores(self, query: str) -> List[float]:
        query_embedding = self.embedding_model.encode([query])[0]
        
        # Cosine similarity
        norm_query = query_embedding / np.linalg.norm(query_embedding)
        norm_corpus = self.corpus_embeddings / np.linalg.norm(self.corpus_embeddings, axis=1, keepdims=True)
        
        scores = np.dot(norm_corpus, norm_query)
        return scores.tolist()
