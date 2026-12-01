"""Cached sentence embedding service for QuizGuard AI (Member 2)."""

from functools import lru_cache
from typing import Sequence

import numpy as np
from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Load and cache the MiniLM sentence embedding model on CPU."""
    try:
        return SentenceTransformer(EMBEDDING_MODEL_NAME, device="cpu")
    except Exception as exc:
        raise RuntimeError(
            f"Failed to load embedding model '{EMBEDDING_MODEL_NAME}': {exc}"
        ) from exc


def encode_text(texts: Sequence[str]) -> np.ndarray:
    """Encode a non-empty sequence of non-empty strings into L2-normalized vectors."""
    if not isinstance(texts, (list, tuple)) or len(texts) == 0:
        raise ValueError("Input 'texts' must be a non-empty list or tuple of strings.")

    for idx, item in enumerate(texts):
        if not isinstance(item, str) or not item.strip():
            raise ValueError(
                f"All items in 'texts' must be non-empty strings (invalid item at index {idx})."
            )

    model = get_embedding_model()
    return model.encode(
        list(texts),
        batch_size=32,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
