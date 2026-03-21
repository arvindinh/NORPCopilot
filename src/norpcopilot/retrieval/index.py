import faiss
import numpy as np
from typing import List, Dict, Any
from .embedding import Embedder

class SchemaRetriever:
    def __init__(self, embedder: Embedder, vector_dim: int = 384):
        self.embedder = embedder
        self.vector_dim = vector_dim
        # Using IndexFlatL2 for exact L2 distance search
        self.index = faiss.IndexFlatL2(vector_dim)
        self.metadata: Dict[int, Dict[str, Any]] = {}

    def add_schemas(self, schema_docs: List[str], metadatas: List[Dict[str, Any]]):
        if len(schema_docs) != len(metadatas):
            raise ValueError("Length of schema_docs and metadatas must be equal.")
        if not schema_docs:
            return

        embeddings = self.embedder.embed(schema_docs)
        if embeddings.shape[1] != self.vector_dim:
            raise ValueError(f"Expected embedding dimension {self.vector_dim}, got {embeddings.shape[1]}")
        
        embeddings = embeddings.astype('float32')
        start_id = self.index.ntotal
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Store metadata mapping
        for i, meta in enumerate(metadatas):
            self.metadata[start_id + i] = meta

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if self.index.ntotal == 0:
            return []

        query_embedding = self.embedder.embed([query]).astype('float32')
        
        # Ensure we don't ask for more results than we have in the index
        actual_top_k = min(top_k, self.index.ntotal)
        
        # Search FAISS index
        distances, indices = self.index.search(query_embedding, actual_top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx in self.metadata:
                metadata = self.metadata[idx].copy()
                metadata['distance'] = float(distances[0][i])
                results.append(metadata)
        
        return results
