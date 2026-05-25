# Reciprocal Rank Fusion for Hybrid Search

Reciprocal Rank Fusion, often abbreviated as RRF, is a simple method for combining multiple ranked retrieval lists. It is commonly used when a RAG system has more than one retriever, such as BM25 and dense vector search. Instead of trying to normalize incompatible score scales, RRF uses only the rank positions of documents.

The basic idea is that a document receives a score based on how highly it appears in each retrieval list. A document ranked first receives more contribution than a document ranked tenth. The common formula is the sum over retrieval systems of 1 divided by k plus the rank. The constant k, often set around 60, reduces the effect of small rank differences and makes the method stable.

RRF is useful because BM25 and dense retrieval scores are not directly comparable. BM25 produces lexical relevance scores, while dense retrieval often uses cosine similarity or dot product. Directly adding these raw scores can be misleading. RRF avoids this by focusing on the ordering from each retriever.

RRF improves robustness. If a chunk appears highly in both dense and sparse lists, it receives a strong combined score. If a chunk appears only in one list, it can still be considered, but it will usually rank below evidence supported by both retrievers. This is helpful when queries contain both semantic intent and exact technical terms.

After RRF, many systems apply a reranker such as a cross-encoder. The RRF stage provides broad recall, while the reranker performs more precise query-document comparison. In an evaluated RAG assistant, this design can improve relevance and citation quality.
