import numpy as np
import pytest
from norpcopilot.retrieval.index import SchemaRetriever
from norpcopilot.retrieval.embedding import Embedder

class MockEmbedder(Embedder):
    def embed(self, texts: list[str]) -> np.ndarray:
        # Generate random embeddings for testing
        return np.random.rand(len(texts), 384).astype('float32')

def test_mock_embedder():
    embedder = MockEmbedder()
    embeddings = embedder.embed(["test 1", "test 2"])
    assert embeddings.shape == (2, 384)

def test_schema_retriever():
    embedder = MockEmbedder()
    retriever = SchemaRetriever(embedder=embedder, vector_dim=384)
    
    docs = ["table 1 summary", "table 2 summary"]
    metadatas = [{"table": "table1"}, {"table": "table2"}]
    
    retriever.add_schemas(docs, metadatas)
    assert retriever.index.ntotal == 2
    
    results = retriever.search("table 1", top_k=1)
    assert len(results) == 1
    assert "table" in results[0]
    assert "distance" in results[0]

def test_schema_retriever_dimension_mismatch():
    embedder = MockEmbedder()
    retriever = SchemaRetriever(embedder=embedder, vector_dim=100)
    
    docs = ["test"]
    metadatas = [{"test": "test"}]
    
    with pytest.raises(ValueError, match="Expected embedding dimension"):
        retriever.add_schemas(docs, metadatas)

def test_schema_retriever_empty():
    embedder = MockEmbedder()
    retriever = SchemaRetriever(embedder=embedder, vector_dim=384)
    results = retriever.search("test")
    assert len(results) == 0
