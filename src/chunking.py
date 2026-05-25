from typing import List, Dict, Any
from .config import CHUNK_SIZE, CHUNK_OVERLAP

class Chunker:
    def __init__(self, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        all_chunks = []
        for doc in documents:
            text = doc["text"]
            doc_id = doc["doc_id"]
            
            start = 0
            chunk_idx = 0
            while start < len(text):
                end = start + self.chunk_size
                chunk_text = text[start:end]
                
                chunk = {
                    "doc_id": doc_id,
                    "chunk_id": f"{doc_id}_{chunk_idx}",
                    "source_path": doc["source_path"],
                    "source_type": doc["source_type"],
                    "title": doc["title"],
                    "text": chunk_text,
                    "page_number": doc.get("page_number")
                }
                all_chunks.append(chunk)
                
                start += (self.chunk_size - self.overlap)
                chunk_idx += 1
                
                if end >= len(text):
                    break
                    
        return all_chunks
