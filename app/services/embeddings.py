"""
Generates sentence embeddings using HuggingFace sentence-transformers.
Model: all-MiniLM-L6-v2 (~80MB, free, cached after first download)
"""
import logging
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from app.utils.config import EMBEDDING_MODEL

logger = logging.getLogger(__name__)

# Module-level cache — load model only once per process
_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    """Return cached embedding model, loading it on first call."""
    global _model
    if _model is None:
        logger.info(f"Loading embedding model '{EMBEDDING_MODEL}'...")
        _model = SentenceTransformer(EMBEDDING_MODEL)
        logger.info("Embedding model loaded and cached.")
    return _model


def get_embedding(text: str) -> np.ndarray:
    """
    Generate a normalized embedding vector for a given text.

    Args:
        text: Input string to embed

    Returns:
        1D numpy array of floats
    """
    model = get_model()
    return model.encode(text, normalize_embeddings=True)


def compute_similarity(text1: str, text2: str) -> float:
    """
    Compute cosine similarity between two texts.

    Args:
        text1: First text (e.g. resume)
        text2: Second text (e.g. job description)

    Returns:
        Similarity score between 0.0 and 1.0
    """
    emb1 = get_embedding(text1).reshape(1, -1)
    emb2 = get_embedding(text2).reshape(1, -1)
    score = cosine_similarity(emb1, emb2)[0][0]
    return float(score)
