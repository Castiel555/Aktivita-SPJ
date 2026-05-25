from typing import List, Dict, Any
from .bm25_retriever import BM25Retriever
from .dense_retriever import DenseRetriever
from .config import RRF_K, RETRIEVAL_TOP_K

class HybridRetriever:
    def __init__(self, bm25_retriever: BM25Retriever, dense_retriever: DenseRetriever, k: int = RRF_K):
        self.bm25 = bm25_retriever
        self.dense = dense_retriever
        self.k = k
        self.chunks = bm25_retriever.chunks

    def retrieve(self, query: str, top_k: int = RETRIEVAL_TOP_K) -> List[Dict[str, Any]]:
        bm25_scores = self.bm25.get_scores(query)
        dense_scores = self.dense.get_scores(query)
        
        # Get ranks
        bm25_ranks = self._get_ranks(bm25_scores)
        dense_ranks = self._get_ranks(dense_scores)
        
        # RRF
        rrf_scores = []
        for i in range(len(self.chunks)):
            score = 1.0 / (self.k + bm25_ranks[i]) + 1.0 / (self.k + dense_ranks[i])
            rrf_scores.append(score)
            
        # Sort and get top_k
        sorted_indices = sorted(range(len(rrf_scores)), key=lambda i: rrf_scores[i], reverse=True)
        
        results = []
        for i in sorted_indices[:top_k]:
            chunk = self.chunks[i].copy()
            chunk["retrieval_score"] = rrf_scores[i]
            results.append(chunk)
            
        return results

    def _get_ranks(self, scores: List[float]) -> List[int]:
        # Sort scores in descending order and get their original indices
        sorted_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        # Create a list where the value at each index is its rank (1-based)
        ranks = [0] * len(scores)
        for rank, index in enumerate(sorted_indices, 1):
            ranks[index] = rank
        return ranks
