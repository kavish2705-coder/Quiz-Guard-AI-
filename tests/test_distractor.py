"""Unit tests for distractor plausibility scoring in core.distractor.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from unittest.mock import patch

import numpy as np

from core.distractor import analyze_distractors


def test_analyze_distractors_scores_off_topic_option_lower() -> None:
    """Off-topic distractor ('Elephant') scores lower than domain-relevant options."""
    mcq = {
        "question_id": "q001",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Elephant"],
        "correct_index": 1,
    }
    evidence = [
        {
            "chunk_id": "chunk_001",
            "page": 1,
            "char_start": 0,
            "char_end": 75,
            "text": "Python built-in data types include List, Tuple, and Dictionary. Tuples are immutable.",
            "similarity": 0.90,
        }
    ]

    # Mock Member 2's encode_text to return deterministic semantic vectors:
    # [context, Tuple(ans), List, Tuple, Dictionary, Elephant]
    mock_vectors = np.array(
        [
            [1.0, 0.0, 0.0],  # context
            [0.95, 0.30, 0.0],  # correct answer: Tuple
            [0.90, 0.35, 0.0],  # List (domain-relevant)
            [0.95, 0.30, 0.0],  # Tuple (skipped in loop)
            [0.88, 0.32, 0.0],  # Dictionary (domain-relevant)
            [0.05, 0.05, 1.0],  # Elephant (off-topic)
        ]
    )

    with patch("core.embeddings.encode_text", return_value=mock_vectors):
        result = analyze_distractors(mcq, evidence)

    assert 0.0 <= result["distractor_quality"] <= 100.0
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["Elephant"]["quality_score"] < by_opt["List"]["quality_score"]
    assert by_opt["Elephant"]["label"] == "weak"
    assert "weak_distractor" in result["flags"]


def test_analyze_distractors_flags_duplicate_options() -> None:
    """Duplicate options receive 0.0 quality score and duplicate_options flag."""
    mcq = {
        "question_id": "q002",
        "question": "Which protocol is encrypted?",
        "options": ["HTTP", "HTTPS", " http ", "FTP"],
        "correct_index": 1,
    }
    evidence = [
        {
            "chunk_id": "chunk_002",
            "page": 1,
            "char_start": 0,
            "char_end": 48,
            "text": "HTTPS encrypts HTTP traffic over TLS connections.",
            "similarity": 0.85,
        }
    ]
    result = analyze_distractors(mcq, evidence)
    assert "duplicate_options" in result["flags"]
    dup_entries = [d for d in result["distractors"] if d["label"] == "duplicate"]
    assert len(dup_entries) == 1
    assert dup_entries[0]["quality_score"] == 0.0


def test_analyze_distractors_flags_length_parity_mismatch() -> None:
    """Extreme length mismatch between correct answer and distractor is flagged."""
    mcq = {
        "question_id": "q003",
        "question": "What does HTTPS provide?",
        "options": [
            "Encrypted communication over TLS",
            "Speed",
            "Encrypted data transfer with certificate-based server authentication and integrity",
            "Caching",
        ],
        "correct_index": 2,
    }
    result = analyze_distractors(mcq, [])
    assert "option_parity_mismatch" in result["flags"]
    assert 0.0 <= result["distractor_quality"] <= 100.0


def test_analyze_distractors_flags_too_similar_to_answer() -> None:
    """A distractor nearly identical to the correct answer is flagged as ambiguous."""
    mcq = {
        "question_id": "q004",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "Immutable Tuple", "List", "Dictionary"],
        "correct_index": 0,
    }
    # [context, Tuple(ans), Tuple, Immutable Tuple, List, Dictionary]
    mock_vectors = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.95, 0.30, 0.0],  # correct answer: Tuple
            [0.95, 0.30, 0.0],  # Tuple (skipped)
            [0.94, 0.31, 0.0],  # Immutable Tuple (cosine sim > 0.99 to Tuple)
            [0.60, 0.80, 0.0],  # List
            [0.55, 0.82, 0.0],  # Dictionary
        ]
    )
    with patch("core.embeddings.encode_text", return_value=mock_vectors):
        result = analyze_distractors(mcq, [])

    assert "ambiguous_distractor" in result["flags"]
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert "too_similar_to_answer" in by_opt["Immutable Tuple"]["flags"]
