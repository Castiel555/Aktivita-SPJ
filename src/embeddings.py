import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List
from .config import DENSE_MODEL_NAME

class EmbeddingModel:
    def __init__(self, model_name: str = DENSE_MODEL_NAME):
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: List[str]) -> np.ndarray:
        return self.model.encode(texts, convert_to_numpy=True)
