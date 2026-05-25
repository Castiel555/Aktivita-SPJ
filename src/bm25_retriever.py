from rank_bm25 import BM25Okapi
from typing import List, Dict, Any

class BM25Retriever:
    def __init__(self, chunks: List[Dict[str, Any]]):
        self.chunks = chunks
        self.tokenized_corpus = [chunk["text"].lower().split() for chunk in chunks]
        self.bm25 = BM25Okapi(self.tokenized_corpus)

    def get_scores(self, query: str) -> List[float]:
        tokenized_query = query.lower().split()
        return self.bm25.get_scores(tokenized_query).tolist()
