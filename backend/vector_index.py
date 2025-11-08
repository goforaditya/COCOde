"""FAISS vector index for semantic search."""
import numpy as np
import faiss
import pickle
from pathlib import Path
from typing import List, Tuple, Optional
from openai import OpenAI
from backend.config import config
from backend.db import SessionLocal, EmbeddingCRUD
import os


class VectorIndex:
    """Manages FAISS vector index for semantic search."""
    
    def __init__(self, index_path: str = "data/vector_store/faiss.index", 
                 metadata_path: str = "data/vector_store/metadata.pkl"):
        self.index_path = Path(index_path)
        self.metadata_path = Path(metadata_path)
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.dimension = 1536  # text-embedding-3-small dimension
        self.index: Optional[faiss.IndexFlatL2] = None
        self.metadata: List[dict] = []
        
        self._load_or_create_index()
        
        # Initialize OpenAI client
        api_key = config.get("api_key") or os.getenv("OPENAI_API_KEY", "")
        api_base = config.get("api_base", "https://api.openai.com/v1")
        self.client = OpenAI(api_key=api_key, base_url=api_base)
    
    def _load_or_create_index(self):
        """Load existing index or create new one."""
        if self.index_path.exists():
            try:
                self.index = faiss.read_index(str(self.index_path))
                if self.metadata_path.exists():
                    with open(self.metadata_path, 'rb') as f:
                        self.metadata = pickle.load(f)
            except Exception as e:
                print(f"Error loading index: {e}")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self):
        """Create a new FAISS index."""
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
    
    def _save_index(self):
        """Save index and metadata to disk."""
        try:
            faiss.write_index(self.index, str(self.index_path))
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
        except Exception as e:
            print(f"Error saving index: {e}")
    
    def get_embedding(self, text: str) -> np.ndarray:
        """Get embedding for text using OpenAI API."""
        try:
            embedding_model = config.get("embedding_model", "text-embedding-3-small")
            response = self.client.embeddings.create(
                input=text,
                model=embedding_model
            )
            embedding = np.array(response.data[0].embedding, dtype='float32')
            return embedding
        except Exception as e:
            print(f"Error getting embedding: {e}")
            return np.zeros(self.dimension, dtype='float32')
    
    def add_text(self, text: str, metadata: dict):
        """Add text with metadata to the index."""
        if not text.strip():
            return
        
        embedding = self.get_embedding(text)
        embedding = embedding.reshape(1, -1)
        
        self.index.add(embedding)
        self.metadata.append({
            "content": text,
            **metadata
        })
        
        self._save_index()
    
    def add_texts(self, texts: List[str], metadatas: List[dict]):
        """Add multiple texts to the index."""
        for text, metadata in zip(texts, metadatas):
            self.add_text(text, metadata)
    
    def search(self, query: str, k: int = 5) -> List[dict]:
        """Search for similar texts."""
        if self.index.ntotal == 0:
            return []
        
        query_embedding = self.get_embedding(query)
        query_embedding = query_embedding.reshape(1, -1)
        
        k = min(k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding, k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.metadata):
                result = self.metadata[idx].copy()
                result['distance'] = float(distances[0][i])
                results.append(result)
        
        return results
    
    def clear_index(self):
        """Clear the entire index."""
        self._create_new_index()
        self._save_index()


# Global vector index instance
vector_index = VectorIndex()
