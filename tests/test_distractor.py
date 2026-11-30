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


def test_length_parity_uses_character_counts_for_single_word_answers() -> None:
    """Single-word options fall back to character counts for length parity."""
    mcq = {
        "question_id": "q_len_char",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Set", "Dictionary"],
        "correct_index": 1,
    }
    result = analyze_distractors(mcq, [])
    by_opt = {d["option"]: d for d in result["distractors"]}
    # Character lengths: 4, 5, 3, 10 -> median = 4.5
    # Dictionary (10 chars) vs 4.5 -> 45.0 < 50.0 -> length_imbalance
    assert by_opt["Dictionary"]["length_parity_score"] == 45.0
    assert "length_imbalance" in by_opt["Dictionary"]["flags"]
    assert 0.0 <= by_opt["List"]["length_parity_score"] <= 100.0


def test_length_parity_flags_long_explanatory_option() -> None:
    """Long explanatory option vs short distractors triggers length_imbalance."""
    mcq = {
        "question_id": "q_len_words",
        "question": "What does HTTPS provide?",
        "options": [
            "Fast caching",
            "Static routing",
            "Encrypted communication with TLS certificates and integrity verification",
            "Plain text",
        ],
        "correct_index": 0,
    }
    result = analyze_distractors(mcq, [])
    by_opt = {d["option"]: d for d in result["distractors"]}
    long_opt = "Encrypted communication with TLS certificates and integrity verification"
    assert by_opt[long_opt]["length_parity_score"] < 50.0
    assert "length_imbalance" in by_opt[long_opt]["flags"]
    assert "option_parity_mismatch" in result["flags"]


def test_structural_parity_numerical_options_consistent_and_mixed() -> None:
    """Consistent numeric options score 100; mixing text with numbers flags mismatch."""
    consistent_mcq = {
        "question_id": "q_num_ok",
        "question": "What is the boiling point of water in Celsius?",
        "options": ["90", "100", "110", "120"],
        "correct_index": 1,
    }
    ok_res = analyze_distractors(consistent_mcq, [])
    assert all(d["format"] == "numeric" for d in ok_res["distractors"])
    assert all(d["structural_parity_score"] == 100.0 for d in ok_res["distractors"])

    mixed_mcq = {
        "question_id": "q_num_bad",
        "question": "What is the boiling point of water in Celsius?",
        "options": ["90", "100", "110", "Very hot water"],
        "correct_index": 1,
    }
    bad_res = analyze_distractors(mixed_mcq, [])
    by_opt = {d["option"]: d for d in bad_res["distractors"]}
    assert by_opt["Very hot water"]["format"] == "short_text"
    assert by_opt["Very hot water"]["structural_parity_score"] < 70.0
    assert "structural_mismatch" in by_opt["Very hot water"]["flags"]


def test_structural_parity_flags_inconsistent_sentence_and_short_formats() -> None:
    """Mixing sentence-like and short_text options flags structural_mismatch."""
    mcq = {
        "question_id": "q_fmt",
        "question": "Which statement describes Python tuples?",
        "options": [
            "Mutable list",
            "Ordered pair",
            "Tuples are immutable sequences that cannot be modified after creation.",
            "Key-value map",
        ],
        "correct_index": 2,
    }
    result = analyze_distractors(mcq, [])
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["Mutable list"]["format"] == "short_text"
    assert by_opt["Mutable list"]["structural_parity_score"] == 100.0

    mcq_outlier = {
        "question_id": "q_fmt2",
        "question": "Which statement describes Python tuples?",
        "options": [
            "Tuples are immutable sequences in Python.",
            "Lists are mutable sequences in Python.",
            "Sets are unordered collections in Python.",
            "Dictionary",
        ],
        "correct_index": 0,
    }
    outlier_res = analyze_distractors(mcq_outlier, [])
    by_opt2 = {d["option"]: d for d in outlier_res["distractors"]}
    assert by_opt2["Dictionary"]["structural_parity_score"] < 70.0
    assert "structural_mismatch" in by_opt2["Dictionary"]["flags"]


def test_uniqueness_assigns_zero_to_duplicate_incorrect_options() -> None:
    """Exact duplicate between two incorrect options assigns 0.0 uniqueness."""
    mcq = {
        "question_id": "q_dup",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "List", "Set", "  list  "],
        "correct_index": 0,
    }
    # Use identical case for exact duplicate check after NFKC/whitespace
    mcq["options"] = ["Tuple", "List", "Set", "  List  "]
    result = analyze_distractors(mcq, [])
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["List"]["uniqueness_score"] == 0.0
    assert by_opt["  List  "]["uniqueness_score"] == 0.0
    assert "duplicate_option" in by_opt["List"]["flags"]
    assert "duplicate_options" in result["flags"]


def test_case_sensitive_python_syntax_preserved_with_warning() -> None:
    """Case-sensitive Python syntax is not penalized structurally and warns on case-only diff."""
    mcq = {
        "question_id": "q_code",
        "question": "Which Python expression creates an empty list?",
        "options": ["list()", "List()", "dict()", "tuple()"],
        "correct_index": 0,
    }
    result = analyze_distractors(mcq, [])
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["List()"]["format"] == "code_like"
    assert by_opt["List()"]["structural_parity_score"] == 100.0
    assert by_opt["List()"]["uniqueness_score"] == 50.0
    assert "case_only_duplicate" in by_opt["List()"]["flags"]
    assert "case_only_duplicate" in result["flags"]
