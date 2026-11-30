"""Unit tests for semantic distractor scoring in core.distractor.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from unittest.mock import patch

import numpy as np
import pytest

from core import embeddings as core_embeddings
from core.distractor import analyze_distractors


def test_analyze_distractors_example_related_and_unrelated_options() -> None:
    """Related distractors score well; unrelated ('Elephant') is flagged and clipped."""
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

    # Batch order: [question, correct_answer(Tuple), List, Tuple, Dictionary, Elephant, source_context]
    mock_vectors = np.array(
        [
            [1.0, 0.0, 0.0],     # question
            [0.65, 0.76, 0.0],   # correct_answer: Tuple
            [0.60, 0.40, 0.69],  # List: ~0.60 to q, ~0.69 to Tuple (near 0.65 target)
            [0.65, 0.76, 0.0],   # Tuple (skipped)
            [0.58, 0.38, 0.72],  # Dictionary: ~0.58 to q, ~0.67 to Tuple
            [-0.20, 0.0, 0.98],  # Elephant: negative similarity to question & context
            [0.98, 0.20, 0.0],   # source_context
        ]
    )

    with patch("core.embeddings.encode_text", return_value=mock_vectors) as mock_encode:
        result = analyze_distractors(mcq, evidence)

    assert mock_encode.call_count == 1
    assert len(mock_encode.call_args[0][0]) == 7
    assert result["used_member2_encoder"] is True
    assert len(result["distractors"]) == 3

    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["List"]["index"] == 0
    assert by_opt["List"]["similarity_quality"] > 90.0
    assert by_opt["List"]["flags"] == []

    assert by_opt["Dictionary"]["index"] == 2
    assert by_opt["Dictionary"]["similarity_quality"] > 90.0
    assert by_opt["Dictionary"]["flags"] == []

    # Negative raw relevance must be clipped to 0.0 and flagged as potentially_unrelated
    assert by_opt["Elephant"]["index"] == 3
    assert by_opt["Elephant"]["raw_relevance"] < 0.25
    assert by_opt["Elephant"]["relevance_score"] == 0.0
    assert "potentially_unrelated" in by_opt["Elephant"]["flags"]
    assert "weak_distractor" in result["flags"]


def test_analyze_distractors_flags_synonymous_answer_above_threshold() -> None:
    """Distractor with answer similarity > 0.92 is flagged as potentially_equivalent."""
    mcq = {
        "question_id": "q002",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "Immutable Tuple", "List", "Dictionary"],
        "correct_index": 0,
    }
    # Batch order: [question, Tuple(ans), Tuple, Immutable Tuple, List, Dictionary]
    mock_vectors = np.array(
        [
            [0.80, 0.60, 0.0],
            [0.70, 0.71, 0.0],   # correct_answer: Tuple
            [0.70, 0.71, 0.0],   # Tuple (skipped)
            [0.72, 0.69, 0.0],   # Immutable Tuple (> 0.99 cosine sim to Tuple)
            [0.60, 0.30, 0.74],  # List
            [0.58, 0.28, 0.77],  # Dictionary
        ]
    )

    with patch("core.embeddings.encode_text", return_value=mock_vectors):
        result = analyze_distractors(mcq, [])

    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["Immutable Tuple"]["answer_similarity"] > 0.92
    assert "potentially_equivalent" in by_opt["Immutable Tuple"]["flags"]
    assert "ambiguous_distractor" in result["flags"]


def test_analyze_distractors_real_embeddings_smoke() -> None:
    """Smoke test using Member 2's real encode_text when implemented."""
    mcq = {
        "question_id": "q_smoke",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Elephant"],
        "correct_index": 1,
    }
    try:
        core_embeddings.encode_text(["smoke check"])
    except NotImplementedError:
        pytest.skip("Member 2 encode_text is not implemented yet.")

    result = analyze_distractors(mcq, [])
    assert result["used_member2_encoder"] is True
    assert len(result["distractors"]) == 3
