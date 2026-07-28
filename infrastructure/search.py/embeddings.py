from typing import List
from application.search.interfaces import EmbeddingGenerator
import hashlib
import math

class LocalEmbeddingGenerator(EmbeddingGenerator):
    """
    Lokaler Embedding Generator.
    Versucht sentence-transformers zu nutzen, bietet aber einen robusten 
    Fallback, um Cloud-Abhängigkeiten oder fehlende Bibliotheken in Tests zu vermeiden.
    """
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self._model = None
        self._try_load_model()

    def _try_load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        except (ImportError, Exception):
            self._model = None

    def generate(self, text: str) -> List[float]:
        if not text:
            return [0.0] * 384
        
        if self._model is not None:
            embedding = self._model.encode(text)
            return embedding.tolist()
        
        # Deterministischer Fallback (384-dimensional)
        dim = 384
        vec = [0.0] * dim
        words = text.lower().split()
        for word in words:
            h = int(hashlib.sha256(word.encode('utf-8')).hexdigest(), 16)
            for i in range(dim):
                vec[i] += math.sin(h + i)
        
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec