import pickle
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.config import RAW_DIR, DISTRACTORS_DIR, DUPLICATES_DIR, PROCESSED_DIR
from src.ingest import DocumentIngester
from src.chunking import Chunker
from src.embeddings import EmbeddingModel
from src.bm25_retriever import BM25Retriever
from src.dense_retriever import DenseRetriever

def build_index():
    print("Ingesting documents...")
    ingester = DocumentIngester(RAW_DIR, DISTRACTORS_DIR, DUPLICATES_DIR)
    docs = ingester.ingest()
    
    print(f"Chunking {len(docs)} documents...")
    chunker = Chunker()
    chunks = chunker.chunk_documents(docs)
    
    print(f"Created {len(chunks)} chunks. Building retrievers...")
    bm25 = BM25Retriever(chunks)
    
    embedding_model = EmbeddingModel()
    dense = DenseRetriever(chunks, embedding_model)
    
    # Save processed data
    with open(PROCESSED_DIR / "chunks.pkl", "wb") as f:
        pickle.dump(chunks, f)
    
    with open(PROCESSED_DIR / "bm25.pkl", "wb") as f:
        pickle.dump(bm25, f)
        
    with open(PROCESSED_DIR / "dense.pkl", "wb") as f:
        pickle.dump(dense, f)
        
    print("Index built successfully.")

if __name__ == "__main__":
    build_index()
