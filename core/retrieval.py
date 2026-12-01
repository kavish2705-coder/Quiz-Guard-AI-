"""Document indexing and semantic evidence retrieval for QuizGuard AI (Member 2)."""

import re

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from core.chunker import create_chunks
from core.embeddings import encode_text, get_embedding_model


def _count_tokens(tokenizer, text: str) -> int:
    """Return total token count including special tokens without truncation."""
    encoded = tokenizer(text, add_special_tokens=True, truncation=False)
    return len(encoded["input_ids"])


def _split_oversized_chunk(chunk: dict, tokenizer, limit: int) -> list[dict]:
    """Split a chunk exceeding model token limit into exact offset-preserving slices."""
    if _count_tokens(tokenizer, chunk["text"]) <= limit:
        return [chunk]

    words = list(re.finditer(r"\S+", chunk["text"]))
    if not words:
        return []

    sub_chunks: list[dict] = []
    start_word = 0

    while start_word < len(words):
        # Find the largest word span [start_word, end_word) that fits within limit.
        lo = start_word + 1
        hi = len(words)
        best_end = -1

        while lo <= hi:
            mid = (lo + hi) // 2
            a_rel = words[start_word].start()
            b_rel = words[mid - 1].end()
            candidate = chunk["text"][a_rel:b_rel]
            if _count_tokens(tokenizer, candidate) <= limit:
                best_end = mid
                lo = mid + 1
            else:
                hi = mid - 1

        if best_end == -1:
            raise ValueError(
                f"Chunk '{chunk['chunk_id']}' contains a single token exceeding "
                f"model max_seq_length ({limit})."
            )

        a_rel = words[start_word].start()
        b_rel = words[best_end - 1].end()
        sub_chunks.append(
            {
                "chunk_id": chunk["chunk_id"],
                "page": chunk["page"],
                "char_start": chunk["char_start"] + a_rel,
                "char_end": chunk["char_start"] + b_rel,
                "text": chunk["text"][a_rel:b_rel],
            }
        )
        start_word = best_end

    return sub_chunks


def _apply_token_limit_preflight(chunks: list[dict]) -> list[dict]:
    """Ensure every chunk fits within the embedding model's max_seq_length."""
    model = get_embedding_model()
    limit = getattr(model, "max_seq_length", None)
    tokenizer = getattr(model, "tokenizer", None)

    if not limit or tokenizer is None:
        return chunks

    checked: list[dict] = []
    for chunk in chunks:
        checked.extend(_split_oversized_chunk(chunk, tokenizer, int(limit)))

    for idx, chunk in enumerate(checked, start=1):
        chunk["chunk_id"] = f"chunk_{idx}"

    return checked


def build_document_index(pages: list[dict]) -> dict:
    """Chunk pages, enforce token limits, and encode passages once into an index."""
    chunks = create_chunks(pages)
    if not chunks:
        raise ValueError("No passages found.")

    chunks = _apply_token_limit_preflight(chunks)
    if not chunks:
        raise ValueError("No passages found.")

    embeddings = encode_text([c["text"] for c in chunks])
    if len(embeddings) != len(chunks):
        raise RuntimeError(
            f"Index alignment error: {len(embeddings)} embeddings for {len(chunks)} chunks."
        )

    return {
        "pages": pages,
        "chunks": chunks,
        "embeddings": embeddings,
    }


def _heavily_overlaps(a: dict, b: dict, threshold: float = 0.5) -> bool:
    """Return True if two chunks on the same page overlap by more than threshold."""
    if a.get("page") != b.get("page"):
        return False
    a_start, a_end = a.get("char_start", 0), a.get("char_end", 0)
    b_start, b_end = b.get("char_start", 0), b.get("char_end", 0)
    overlap = max(0, min(a_end, b_end) - max(a_start, b_start))
    min_len = min(a_end - a_start, b_end - b_start)
    return min_len > 0 and (overlap / min_len) > threshold


def retrieve_evidence(
    query: str,
    document_index: dict,
    top_k: int = 3,
) -> list[dict]:
    """Retrieve the top-K most semantically similar passages for a query."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")

    chunks = document_index.get("chunks") if isinstance(document_index, dict) else None
    embeddings = (
        document_index.get("embeddings") if isinstance(document_index, dict) else None
    )
    if not chunks or embeddings is None or len(embeddings) == 0:
        raise ValueError("Document index is empty or invalid.")
    if len(chunks) != len(embeddings):
        raise ValueError("Document index is misaligned.")

    k = min(top_k, len(chunks))
    query_embedding = encode_text([query])
    scores = cosine_similarity(query_embedding, embeddings)[0]
    order = np.argsort(-scores, kind="stable")

    selected_indices: list[int] = []
    for raw_idx in order:
        idx = int(raw_idx)
        candidate = chunks[idx]
        if not any(_heavily_overlaps(candidate, chunks[s]) for s in selected_indices):
            selected_indices.append(idx)
            if len(selected_indices) == k:
                break

    if len(selected_indices) < k:
        selected_set = set(selected_indices)
        for raw_idx in order:
            idx = int(raw_idx)
            if idx not in selected_set:
                selected_indices.append(idx)
                selected_set.add(idx)
                if len(selected_indices) == k:
                    break

    return [
        {
            **chunks[idx],
            "similarity": float(scores[idx]),
        }
        for idx in selected_indices
    ]
