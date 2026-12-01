"""Unit tests for weighted distractor scoring in core.distractor.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

import json
from unittest.mock import patch

import numpy as np
import pytest

from core import embeddings as core_embeddings
from core.distractor import (
    analyze_distractors,
    classify_distractor,
    compute_weighted_distractor_score,
)


def test_weighted_scoring_hand_calculated_example() -> None:
    """Verify 80, 70, 100, 80, 100 yields exact weighted score 82.0."""
    score = compute_weighted_distractor_score(
        {
            "relevance": 80,
            "similarity_quality": 70,
            "length_parity": 100,
            "structural_parity": 80,
            "uniqueness": 100,
        }
    )
    assert score == 82.0
    assert classify_distractor(score) == "strong"


def test_classification_boundaries_and_critical_overrides() -> None:
    """Verify exact boundaries at 49.99, 50, 74.99, 75 and critical overrides."""
    assert classify_distractor(49.99) == "weak"
    assert classify_distractor(50.0) == "needs_improvement"
    assert classify_distractor(74.99) == "needs_improvement"
    assert classify_distractor(75.0) == "strong"

    # Critical overrides must trump high scores
    assert classify_distractor(95.0, ["duplicate"]) == "duplicate"
    assert classify_distractor(95.0, ["potentially_equivalent"]) == "potentially_ambiguous"
    assert classify_distractor(95.0, ["factually_supported"]) == "potentially_ambiguous"


def test_weighted_scoring_rejects_invalid_component_values() -> None:
    """Out-of-range, non-finite, boolean, or missing components raise ValueError."""
    base = {
        "relevance": 80.0,
        "similarity_quality": 70.0,
        "length_parity": 100.0,
        "structural_parity": 80.0,
        "uniqueness": 100.0,
    }
    for bad_val in (-0.01, 100.01, float("nan"), float("inf"), True, "80"):
        bad_scores = {**base, "relevance": bad_val}
        with pytest.raises(ValueError):
            compute_weighted_distractor_score(bad_scores)

    missing = {k: v for k, v in base.items() if k != "uniqueness"}
    with pytest.raises(ValueError, match="uniqueness"):
        compute_weighted_distractor_score(missing)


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

    mock_vectors = np.array(
        [
            [1.0, 0.0, 0.0],     # question
            [0.65, 0.76, 0.0],   # correct_answer: Tuple
            [0.60, 0.40, 0.69],  # List
            [0.65, 0.76, 0.0],   # Tuple
            [0.58, 0.38, 0.72],  # Dictionary
            [-0.20, 0.0, 0.98],  # Elephant
            [0.98, 0.20, 0.0],   # source_context
        ]
    )

    with patch("core.embeddings.encode_text", return_value=mock_vectors):
        result = analyze_distractors(mcq, evidence)

    assert len(result["distractors"]) == 3
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["List"]["option_index"] == 0
    assert by_opt["List"]["component_scores"]["similarity_quality"] > 90.0
    assert by_opt["Elephant"]["option_index"] == 3
    assert by_opt["Elephant"]["component_scores"]["relevance"] == 0.0
    assert "unrelated" in by_opt["Elephant"]["flags"]
    assert "raw_diagnostics" in by_opt["Elephant"]
    assert json.dumps(result)


def test_analyze_distractors_flags_synonymous_answer_above_threshold() -> None:
    """Distractor > 0.92 answer similarity overrides to potentially_ambiguous."""
    mcq = {
        "question_id": "q002",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "Immutable Tuple", "List", "Dictionary"],
        "correct_index": 0,
    }
    mock_vectors = np.array(
        [
            [0.80, 0.60, 0.0],
            [0.70, 0.71, 0.0],   # correct_answer: Tuple
            [0.70, 0.71, 0.0],   # Tuple
            [0.72, 0.69, 0.0],   # Immutable Tuple (> 0.92 cosine sim)
            [0.60, 0.30, 0.74],  # List
            [0.58, 0.28, 0.77],  # Dictionary
        ]
    )

    with patch("core.embeddings.encode_text", return_value=mock_vectors):
        result = analyze_distractors(mcq, [])

    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["Immutable Tuple"]["classification"] == "potentially_ambiguous"
    assert "potentially_equivalent" in by_opt["Immutable Tuple"]["flags"]
    assert "human_review_required" in by_opt["Immutable Tuple"]["flags"]
    assert "human review" in by_opt["Immutable Tuple"]["recommendation"].lower()


def test_analyze_distractors_duplicate_override_forces_zero_scores() -> None:
    """Exact duplicate forces uniqueness=0.0, quality_score=0.0, classification='duplicate'."""
    mcq = {
        "question_id": "q_dup",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "List", "Set", "  List  "],
        "correct_index": 0,
    }
    result = analyze_distractors(mcq, [])
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["List"]["component_scores"]["uniqueness"] == 0.0
    assert by_opt["List"]["quality_score"] == 0.0
    assert by_opt["List"]["classification"] == "duplicate"
    assert "duplicate" in by_opt["List"]["flags"]


def test_analyze_distractors_all_possible_correct_indices_and_json_serializable() -> None:
    """Every correct_index 0..3 returns 3 JSON-serializable distractor dicts."""
    base_options = ["List", "Tuple", "Dictionary", "Set"]
    for correct_idx in range(4):
        mcq = {
            "question_id": f"q_idx_{correct_idx}",
            "question": "Which Python data type is immutable?",
            "options": base_options,
            "correct_index": correct_idx,
        }
        result = analyze_distractors(mcq, [])
        assert len(result["distractors"]) == 3
        returned_indices = {d["option_index"] for d in result["distractors"]}
        assert returned_indices == {0, 1, 2, 3} - {correct_idx}
        for d in result["distractors"]:
            assert {
                "option_index",
                "option",
                "quality_score",
                "classification",
                "component_scores",
                "flags",
                "recommendation",
            }.issubset(d.keys())
        json.dumps(result)


def test_length_and_structural_parity_and_case_sensitive_code() -> None:
    """Verify length imbalance, numeric/prose mismatch, and case-sensitive Python syntax."""
    long_mcq = {
        "question_id": "q_len",
        "question": "What does HTTPS provide?",
        "options": [
            "Fast caching",
            "Static routing",
            "Encrypted communication with TLS certificates and integrity verification",
            "Plain text",
        ],
        "correct_index": 0,
    }
    long_res = analyze_distractors(long_mcq, [])
    long_opt = "Encrypted communication with TLS certificates and integrity verification"
    by_long = {d["option"]: d for d in long_res["distractors"]}
    assert by_long[long_opt]["component_scores"]["length_parity"] < 50.0
    assert "length_imbalance" in by_long[long_opt]["flags"]

    mixed_mcq = {
        "question_id": "q_num",
        "question": "What is the boiling point of water in Celsius?",
        "options": ["90", "100", "110", "Very hot water"],
        "correct_index": 1,
    }
    mixed_res = analyze_distractors(mixed_mcq, [])
    by_mixed = {d["option"]: d for d in mixed_res["distractors"]}
    assert "structural_mismatch" in by_mixed["Very hot water"]["flags"]

    code_mcq = {
        "question_id": "q_code",
        "question": "Which Python expression creates an empty list?",
        "options": ["list()", "List()", "dict()", "tuple()"],
        "correct_index": 0,
    }
    code_res = analyze_distractors(code_mcq, [])
    by_code = {d["option"]: d for d in code_res["distractors"]}
    assert by_code["List()"]["raw_diagnostics"]["format"] == "code_like"
    assert by_code["List()"]["component_scores"]["structural_parity"] == 100.0
    assert "case_only_duplicate" in by_code["List()"]["flags"]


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


def test_analyze_distractors_handles_runtime_error_with_degraded_mode_flag() -> None:
    """RuntimeError from Member 2's encoder falls back to TF-IDF and flags degraded_mode."""
    mcq = {
        "question_id": "q_deg",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }
    with patch("core.embeddings.encode_text", side_effect=RuntimeError("HF offline")):
        result = analyze_distractors(mcq, [])

    assert result["used_member2_encoder"] is False
    assert result["degraded_mode"] is True
    assert result["embedding_backend"] == "tfidf_fallback"
    assert "tfidf_degraded_mode" in result["flags"]
    assert result["needs_review"] is True


def test_analyze_distractors_rejects_malformed_or_non_finite_embeddings() -> None:
    """Bug 7: Non-finite (NaN/inf) or zero-width embeddings fall back to TF-IDF degraded mode."""
    mcq = {
        "question_id": "q_bug7",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }
    nan_vectors = np.full((6, 3), np.nan)
    with patch("core.embeddings.encode_text", return_value=nan_vectors):
        res_nan = analyze_distractors(mcq, [])
    assert res_nan["used_member2_encoder"] is False
    assert res_nan["degraded_mode"] is True
    assert "tfidf_degraded_mode" in res_nan["flags"]

    zero_dim_vectors = np.zeros((6, 0))
    with patch("core.embeddings.encode_text", return_value=zero_dim_vectors):
        res_zero = analyze_distractors(mcq, [])
    assert res_zero["used_member2_encoder"] is False
    assert res_zero["degraded_mode"] is True
