from functools import lru_cache

from sentence_transformers import SentenceTransformer
import numpy as np

# Load once when server starts
model = SentenceTransformer("all-MiniLM-L6-v2")

@lru_cache(maxsize=512)
def _embed_text_cached(text: str):
    embedding = model.encode(text)
    return tuple(float(value) for value in embedding)


def embed_text(text: str) -> np.ndarray:
    """
    Converts cleaned text into a semantic vector
    """
    if not text or len(text) < 10:
        return np.zeros(384)

    return np.asarray(_embed_text_cached(text), dtype=float)
