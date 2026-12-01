"""Unit tests for core/chunker.py."""

import pytest

from core.chunker import create_chunks


def test_create_chunks_250_words_overlap_and_exact_slices():
    words = [f"w{i}" for i in range(1, 251)]
    text = " ".join(words)
    pages = [{"page": 1, "text": text}]

    chunks = create_chunks(pages, size=120, overlap=30)

    assert len(chunks) == 3
    assert [c["chunk_id"] for c in chunks] == ["chunk_1", "chunk_2", "chunk_3"]
    assert chunks[0]["text"].split()[0] == "w1"
    assert chunks[0]["text"].split()[-1] == "w120"
    assert chunks[1]["text"].split()[0] == "w91"
    assert chunks[1]["text"].split()[-1] == "w210"
    assert chunks[2]["text"].split()[0] == "w181"
    assert chunks[2]["text"].split()[-1] == "w250"

    for c in chunks:
        assert c["page"] == 1
        assert c["text"] == text[c["char_start"] : c["char_end"]]


def test_create_chunks_short_page_single_chunk():
    text = "  Tuples\tare   immutable.\n"
    pages = [{"page": 2, "text": text}]

    chunks = create_chunks(pages, size=120, overlap=30)

    assert len(chunks) == 1
    c = chunks[0]
    assert c["page"] == 2
    assert c["text"] == "Tuples\tare   immutable."
    assert c["text"] == text[c["char_start"] : c["char_end"]]


def test_create_chunks_skips_empty_pages_and_keeps_page_boundaries():
    pages = [
        {"page": 1, "text": "alpha beta gamma"},
        {"page": 2, "text": "   \n\t  "},
        {"page": 3, "text": "delta epsilon"},
    ]

    chunks = create_chunks(pages, size=2, overlap=1)

    assert [(c["page"], c["text"]) for c in chunks] == [
        (1, "alpha beta"),
        (1, "beta gamma"),
        (3, "delta epsilon"),
    ]
    pages_by_num = {p["page"]: p["text"] for p in pages}
    for c in chunks:
        assert c["text"] == pages_by_num[c["page"]][c["char_start"] : c["char_end"]]


def test_create_chunks_invalid_configuration():
    pages = [{"page": 1, "text": "one two three"}]
    for size, overlap in [(0, 0), (-5, 0), (10, -1), (10, 10), (10, 15)]:
        with pytest.raises(ValueError, match="Invalid chunk configuration"):
            create_chunks(pages, size=size, overlap=overlap)
