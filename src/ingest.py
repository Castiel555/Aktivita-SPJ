import os
from pathlib import Path
from bs4 import BeautifulSoup
from pypdf import PdfReader
from typing import List, Dict, Any

class DocumentIngester:
    def __init__(self, raw_dir: Path, dist_dir: Path, dup_dir: Path):
        self.raw_dir = raw_dir
        self.dist_dir = dist_dir
        self.dup_dir = dup_dir

    def ingest(self) -> List[Dict[str, Any]]:
        documents = []
        
        # Process all directories
        for directory in [self.raw_dir, self.dist_dir, self.dup_dir]:
            if not directory.exists():
                continue
            for root, _, files in os.walk(directory):
                for file in files:
                    file_path = Path(root) / file
                    docs = self._process_file(file_path)
                    if docs:
                        if isinstance(docs, list):
                            documents.extend(docs)
                        else:
                            documents.append(docs)
        
        return documents

    def _process_file(self, file_path: Path) -> Any:
        ext = file_path.suffix.lower()
        title = file_path.stem
        
        try:
            if ext == ".md":
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                return {
                    "doc_id": str(file_path.name),
                    "title": title,
                    "text": content,
                    "source_path": str(file_path),
                    "source_type": "md",
                    "page_number": 1
                }
            elif ext == ".html":
                with open(file_path, "r", encoding="utf-8") as f:
                    soup = BeautifulSoup(f.read(), "html.parser")
                    content = soup.get_text()
                    if soup.title:
                        title = soup.title.string
                return {
                    "doc_id": str(file_path.name),
                    "title": title,
                    "text": content,
                    "source_path": str(file_path),
                    "source_type": "html",
                    "page_number": 1
                }
            elif ext == ".pdf":
                reader = PdfReader(file_path)
                pages = []
                for i, page in enumerate(reader.pages):
                    text = page.extract_text()
                    if text.strip():
                        pages.append({
                            "doc_id": str(file_path.name),
                            "title": title,
                            "text": text,
                            "source_path": str(file_path),
                            "source_type": "pdf",
                            "page_number": i + 1
                        })
                return pages
            else:
                return None
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return None
