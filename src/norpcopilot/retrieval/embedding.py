from typing import Protocol, List
import numpy as np
from sentence_transformers import SentenceTransformer

class Embedder(Protocol):
    def embed(self, texts: List[str]) -> np.ndarray:
        """Embeds a list of texts into a numpy array of vectors."""
        ...

class SentenceTransformerEmbedder:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        self.model = SentenceTransformer(model_name)
    
    def embed(self, texts: List[str]) -> np.ndarray:
        # Encode returns a numpy array or torch tensor
        # We ensure it returns a numpy array
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings
