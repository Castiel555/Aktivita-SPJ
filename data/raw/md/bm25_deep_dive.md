# BM25 and Sparse Retrieval

BM25 is a classic sparse retrieval algorithm based on lexical term matching. It scores documents according to how often query terms appear, while adjusting for document length and diminishing returns from repeated terms. BM25 is useful in RAG systems because it can retrieve documents that share exact terminology with the query, such as names of models, abbreviations, or technical phrases.

Sparse retrieval differs from dense retrieval. Dense retrieval embeds queries and documents into vectors and compares semantic similarity. It can find conceptually related passages even when the words are not identical. BM25, on the other hand, is strong when exact keywords matter. For example, a query containing BM25, RRF, or ReAct may be handled well by lexical matching.

Hybrid retrieval combines sparse and dense methods to improve recall. A dense retriever may find semantically similar text, while BM25 may find exact matches that the embedding model misses. The two result lists can then be combined by Reciprocal Rank Fusion. This approach is often more robust than either method alone.

BM25 also has limitations. It does not understand meaning beyond tokens, and it can fail when the user uses synonyms not present in the document. It may also retrieve distractor documents that contain matching keywords but false claims. Therefore BM25 results should be reranked and validated before being used as evidence in a final answer.

In this project, BM25 acts as the sparse part of hybrid search. Its role is not to generate answers, but to provide candidate chunks that can be fused with dense retrieval results and reranked before the agent cites them.
