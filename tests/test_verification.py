"""Unit tests for combined MCQ verification in core.verification.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from unittest.mock import patch

from core.recommendations import generate_recommendations
from core.validation import validate_mcq
from core.verification import verify_mcq


def test_validate_mcq_accepts_valid_contract() -> None:
    """Valid MCQ matching the shared contract passes with no errors or flags."""
    mcq = {
        "question_id": "q001",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }
    result = validate_mcq(mcq)
    assert result["is_valid"] is True
    assert result["errors"] == []
    assert result["warnings"] == []
    assert result["flags"] == []


def test_validate_mcq_rejects_bool_and_out_of_bounds_correct_index() -> None:
    """Boolean or out-of-bounds correct_index must fail validation."""
    bool_mcq = {
        "question_id": "q002",
        "question": "Is Python dynamically typed?",
        "options": ["Yes", "No"],
        "correct_index": True,
    }
    bool_res = validate_mcq(bool_mcq)
    assert bool_res["is_valid"] is False
    assert "invalid_correct_index" in bool_res["flags"]

    oob_mcq = {
        "question_id": "q003",
        "question": "Which is immutable?",
        "options": ["List", "Tuple"],
        "correct_index": 2,
    }
    oob_res = validate_mcq(oob_mcq)
    assert oob_res["is_valid"] is False
    assert "correct_index_out_of_bounds" in oob_res["flags"]


def test_validate_mcq_rejects_missing_fields_and_insufficient_options() -> None:
    """Missing question_id, empty question, or <2 options fail validation."""
    mcq = {
        "question_id": " ",
        "question": "",
        "options": ["Only one"],
        "correct_index": 0,
    }
    result = validate_mcq(mcq)
    assert result["is_valid"] is False
    assert "missing_question_id" in result["flags"]
    assert "empty_question" in result["flags"]
    assert "insufficient_options" in result["flags"]


def test_validate_mcq_flags_duplicate_options_as_warning() -> None:
    """Duplicate options are flagged as a warning so downstream checks can still run."""
    mcq = {
        "question_id": "q004",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", " list ", "Set"],
        "correct_index": 1,
    }
    result = validate_mcq(mcq)
    assert result["is_valid"] is True
    assert "duplicate_options" in result["flags"]
    assert len(result["warnings"]) == 1


def test_validate_mcq_validates_optional_option_claims() -> None:
    """Optional option_claims must match options length and contain non-empty strings."""
    valid_mcq = {
        "question_id": "q005",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple"],
        "correct_index": 1,
        "option_claims": [
            "A list is an immutable Python data type.",
            "A tuple is an immutable Python data type.",
        ],
    }
    assert validate_mcq(valid_mcq)["is_valid"] is True

    invalid_mcq = {
        "question_id": "q006",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple"],
        "correct_index": 1,
        "option_claims": ["Only one claim"],
    }
    invalid_res = validate_mcq(invalid_mcq)
    assert invalid_res["is_valid"] is False
    assert "invalid_option_claims" in invalid_res["flags"]


def test_generate_recommendations_maps_and_deduplicates_flags() -> None:
    """Known flags produce deduplicated, human-readable recommendations."""
    recs = generate_recommendations(
        ["weak_distractor", "weak_distractor", "contradicted_by_evidence"]
    )
    assert len(recs) == 2
    assert any("distractor" in r.lower() for r in recs)
    assert any("contradict" in r.lower() for r in recs)
    assert generate_recommendations([]) == []


def test_verify_mcq_end_to_end_supported_contract() -> None:
    """verify_mcq returns all Shared Verification Result Contract keys."""
    mcq = {
        "question_id": "q001",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Elephant"],
        "correct_index": 1,
    }
    mock_evidence = [
        {
            "chunk_id": "chunk_001",
            "page": 1,
            "char_start": 0,
            "char_end": 75,
            "text": "Python built-in data types include List, Tuple, and Dictionary. Tuples are immutable.",
            "similarity": 0.89,
        }
    ]
    mock_index = {"pages": [], "chunks": [], "embeddings": None}

    with patch("core.retrieval.retrieve_evidence", return_value=mock_evidence):
        result = verify_mcq(mcq, mock_index)

    expected_keys = {
        "question_id",
        "question",
        "correct_answer",
        "grounding_status",
        "retrieval_score",
        "evidence",
        "distractors",
        "distractor_quality",
        "flags",
        "recommendations",
        "needs_review",
    }
    assert expected_keys.issubset(result.keys())
    assert result["question_id"] == "q001"
    assert result["correct_answer"] == "Tuple"
    assert result["grounding_status"] == "supported"
    assert result["retrieval_score"] == 0.89
    assert len(result["distractors"]) == 3
    assert 0.0 <= result["distractor_quality"] <= 100.0


def test_verify_mcq_handles_invalid_mcq_without_calling_retrieval() -> None:
    """Invalid MCQ returns a contract-compliant failure without calling retrieval."""
    invalid_mcq = {
        "question_id": "q_bad",
        "question": "",
        "options": ["Only one"],
        "correct_index": 5,
    }
    with patch("core.retrieval.retrieve_evidence") as mock_retrieve:
        result = verify_mcq(invalid_mcq, {"pages": [], "chunks": [], "embeddings": None})

    mock_retrieve.assert_not_called()
    assert result["grounding_status"] == "unsupported"
    assert result["needs_review"] is True
    assert "empty_question" in result["flags"]
    assert len(result["recommendations"]) >= 1
