"""Page-aware overlapping text chunker for QuizGuard AI (Member 2)."""

import re


def create_chunks(
    pages: list[dict],
    size: int = 120,
    overlap: int = 30,
) -> list[dict]:
    """Split page records into overlapping word-window chunks with exact offsets.

    Processes each page independently so chunks never cross page boundaries.
    Character offsets (char_start inclusive, char_end exclusive) index directly
    into each page's original text: page["text"][char_start:char_end] == text.
    """
    if size <= 0 or not (0 <= overlap < size):
        raise ValueError(
            "Invalid chunk configuration: require size > 0 and 0 <= overlap < size."
        )

    chunks: list[dict] = []
    stride = size - overlap

    for page in pages:
        text = page["text"]
        words = list(re.finditer(r"\S+", text))
        if not words:
            continue

        for start in range(0, len(words), stride):
            end = min(start + size, len(words))
            char_start = words[start].start()
            char_end = words[end - 1].end()
            chunks.append(
                {
                    "chunk_id": f"chunk_{len(chunks) + 1}",
                    "page": page["page"],
                    "char_start": char_start,
                    "char_end": char_end,
                    "text": text[char_start:char_end],
                }
            )
            if end == len(words):
                break

    return chunks
