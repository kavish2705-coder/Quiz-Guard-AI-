"""Unit tests for core/retrieval.py (using mocked embeddings)."""

import numpy as np
import pytest

from core.retrieval import build_document_index, retrieve_evidence


class _FakeModel:
    """Minimal fake SentenceTransformer for token-limit preflight tests."""

    def __init__(self, max_seq_length: int = 128):
        self.max_seq_length = max_seq_length

    @staticmethod
    def tokenizer(text: str, add_special_tokens: bool = True, truncation: bool = False):
        # 1 token per word + 2 special tokens ([CLS], [SEP])
        tokens = text.split()
        extra = 2 if add_special_tokens else 0
        return {"input_ids": list(range(len(tokens) + extra))}


def _fake_encode(texts):
    """Deterministic unit-norm embeddings keyed by topic keywords."""
    vectors = []
    for t in texts:
        low = t.lower()
        if "tuple" in low or "immutable" in low:
            v = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        elif "list" in low or "mutable" in low:
            v = np.array([0.0, 1.0, 0.0], dtype=np.float32)
        else:
            v = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        vectors.append(v)
    return np.vstack(vectors)


def test_build_document_index_aligns_chunks_and_embeddings(monkeypatch):
    monkeypatch.setattr("core.retrieval.get_embedding_model", lambda: _FakeModel(128))
    monkeypatch.setattr("core.retrieval.encode_text", _fake_encode)

    pages = [
        {"page": 1, "text": "Tuples are immutable sequences."},
        {"page": 2, "text": "Lists are mutable sequences."},
    ]
    index = build_document_index(pages)

    assert index["pages"] == pages
    assert len(index["chunks"]) == 2
    assert index["embeddings"].shape == (2, 3)


def test_build_document_index_splits_oversized_chunks_preserving_offsets(monkeypatch):
    # max_seq_length=6 -> at most 4 words per chunk (4 words + 2 special tokens)
    monkeypatch.setattr("core.retrieval.get_embedding_model", lambda: _FakeModel(6))
    monkeypatch.setattr("core.retrieval.encode_text", _fake_encode)

    text = "  one two three   four five six seven eight nine  "
    pages = [{"page": 3, "text": text}]
    index = build_document_index(pages)

    assert len(index["chunks"]) == 3
    assert [c["chunk_id"] for c in index["chunks"]] == [
        "chunk_1",
        "chunk_2",
        "chunk_3",
    ]
    for c in index["chunks"]:
        assert c["page"] == 3
        assert len(c["text"].split()) <= 4
        assert c["text"] == text[c["char_start"] : c["char_end"]]


def test_build_document_index_rejects_unsplittable_single_token(monkeypatch):
    # max_seq_length=2 -> 0 words can fit once 2 special tokens are added
    monkeypatch.setattr("core.retrieval.get_embedding_model", lambda: _FakeModel(2))
    monkeypatch.setattr("core.retrieval.encode_text", _fake_encode)

    pages = [{"page": 1, "text": "superlongtoken"}]
    with pytest.raises(ValueError, match="max_seq_length"):
        build_document_index(pages)


def test_build_document_index_rejects_empty_pages():
    with pytest.raises(ValueError, match="No passages found"):
        build_document_index([{"page": 1, "text": "   \n  "}])


def test_retrieve_evidence_ranks_descending_with_stable_ties(monkeypatch):
    monkeypatch.setattr("core.retrieval.get_embedding_model", lambda: _FakeModel(128))
    monkeypatch.setattr("core.retrieval.encode_text", _fake_encode)

    pages = [
        {"page": 1, "text": "Elephants are large mammals."},
        {"page": 2, "text": "Tuples are immutable in Python."},
        {"page": 3, "text": "Another tuple fact here."},
    ]
    index = build_document_index(pages)
    results = retrieve_evidence("Which type is immutable? Tuple", index, top_k=3)

    assert len(results) == 3
    # Pages 2 and 3 both tie with similarity 1.0; stable sort keeps page 2 before page 3.
    assert [r["page"] for r in results] == [2, 3, 1]
    assert results[0]["similarity"] >= results[1]["similarity"] >= results[2]["similarity"]
    assert all(isinstance(r["similarity"], float) for r in results)


def test_retrieve_evidence_caps_top_k_at_available_chunks(monkeypatch):
    monkeypatch.setattr("core.retrieval.get_embedding_model", lambda: _FakeModel(128))
    monkeypatch.setattr("core.retrieval.encode_text", _fake_encode)

    pages = [{"page": 1, "text": "Tuples are immutable."}]
    index = build_document_index(pages)
    results = retrieve_evidence("Tuple", index, top_k=5)

    assert len(results) == 1
    assert results[0]["page"] == 1


def test_retrieve_evidence_rejects_invalid_inputs(monkeypatch):
    monkeypatch.setattr("core.retrieval.get_embedding_model", lambda: _FakeModel(128))
    monkeypatch.setattr("core.retrieval.encode_text", _fake_encode)

    index = build_document_index([{"page": 1, "text": "Tuples are immutable."}])

    with pytest.raises(ValueError, match="non-empty string"):
        retrieve_evidence("   ", index)

    with pytest.raises(ValueError, match="positive integer"):
        retrieve_evidence("Tuple", index, top_k=0)

    with pytest.raises(ValueError, match="empty or invalid"):
        retrieve_evidence("Tuple", {"chunks": [], "embeddings": np.empty((0, 3))})


def test_retrieve_evidence_diversifies_heavily_overlapping_chunks(monkeypatch):
    monkeypatch.setattr("core.retrieval.encode_text", _fake_encode)

    # Chunk 0 and Chunk 1 overlap heavily on page 1; Chunk 2 is distinct on page 2.
    index = {
        "pages": [
            {"page": 1, "text": "Tuples are immutable sequences in Python."},
            {"page": 2, "text": "Lists are mutable sequences in Python."},
        ],
        "chunks": [
            {
                "chunk_id": "chunk_1",
                "page": 1,
                "char_start": 0,
                "char_end": 39,
                "text": "Tuples are immutable sequences in Python.",
            },
            {
                "chunk_id": "chunk_2",
                "page": 1,
                "char_start": 5,
                "char_end": 39,
                "text": "s are immutable sequences in Python.",
            },
            {
                "chunk_id": "chunk_3",
                "page": 2,
                "char_start": 0,
                "char_end": 36,
                "text": "Lists are mutable sequences in Python.",
            },
        ],
        "embeddings": np.array(
            [
                [1.0, 0.0, 0.0],
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
            ],
            dtype=np.float32,
        ),
    }

    results = retrieve_evidence("Tuple", index, top_k=2)
    assert [r["chunk_id"] for r in results] == ["chunk_1", "chunk_3"]
