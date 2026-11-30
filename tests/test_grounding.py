"""Unit tests for factual grounding and ambiguity detection in core.grounding.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from unittest.mock import patch

import pytest

from core import retrieval as core_retrieval
from core.grounding import baseline_grounding, detect_ambiguity, verify_grounding


def test_verify_grounding_supports_explicitly_grounded_answer() -> None:
    """Explicitly supported answer with strong retrieval yields 'supported'."""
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
            "char_end": 54,
            "text": "Tuples are immutable sequences in Python, unlike lists.",
            "similarity": 0.89,
        }
    ]
    result = verify_grounding(mcq, evidence)
    assert result["grounding_status"] == "supported"
    assert result["needs_review"] is False
    assert result["contradiction_detected"] is False
    assert result["flags"] == []


def test_verify_grounding_does_not_confuse_similarity_with_correctness() -> None:
    """High semantic similarity with an antonym/contradiction must fail grounding."""
    mcq = {
        "question_id": "q002",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 0,  # Incorrectly marks List as immutable
    }
    evidence = [
        {
            "chunk_id": "chunk_002",
            "page": 2,
            "char_start": 0,
            "char_end": 42,
            "text": "A list is a mutable sequence in Python.",
            "similarity": 0.91,
        }
    ]
    result = verify_grounding(mcq, evidence)
    assert result["grounding_status"] == "unsupported"
    assert result["contradiction_detected"] is True
    assert "contradicted_by_evidence" in result["flags"]
    assert result["needs_review"] is True


def test_verify_grounding_catches_numeric_mismatch() -> None:
    """High-similarity passage with a conflicting number must not be supported."""
    mcq = {
        "question_id": "q003",
        "question": "What is the boiling point of water at sea level?",
        "options": ["90", "100", "110", "120"],
        "correct_index": 0,
    }
    evidence = [
        {
            "chunk_id": "chunk_003",
            "page": 1,
            "char_start": 0,
            "char_end": 44,
            "text": "Water boils at 100 degrees Celsius at sea level.",
            "similarity": 0.92,
        }
    ]
    result = verify_grounding(mcq, evidence)
    assert result["grounding_status"] == "unsupported"
    assert result["contradiction_detected"] is True


def test_verify_grounding_handles_empty_evidence() -> None:
    """Empty evidence list returns unsupported with no_evidence_found flag."""
    mcq = {
        "question_id": "q004",
        "question": "Which protocol is encrypted?",
        "options": ["HTTP", "HTTPS"],
        "correct_index": 1,
    }
    result = verify_grounding(mcq, [])
    assert result["grounding_status"] == "unsupported"
    assert result["retrieval_score"] == 0.0
    assert "no_evidence_found" in result["flags"]


def test_detect_ambiguity_flags_multiple_supported_options() -> None:
    """When evidence supports a distractor as well, ambiguity is flagged."""
    mcq = {
        "question_id": "q005",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "FrozenSet", "Dictionary"],
        "correct_index": 1,
    }
    evidence = [
        {
            "chunk_id": "chunk_004",
            "page": 3,
            "char_start": 0,
            "char_end": 78,
            "text": "Both Tuple and FrozenSet are immutable built-in Python data types.",
            "similarity": 0.88,
        }
    ]
    result = detect_ambiguity(mcq, evidence)
    assert result["is_ambiguous"] is True
    assert "multiple_supported_options" in result["flags"]
    assert any(item["option"] == "FrozenSet" for item in result["ambiguous_options"])


def test_detect_ambiguity_passes_clean_single_answer() -> None:
    """Clear single-answer evidence does not trigger ambiguity."""
    mcq = {
        "question_id": "q006",
        "question": "Which protocol serves web pages over an encrypted connection?",
        "options": ["HTTP", "FTP", "HTTPS", "SMTP"],
        "correct_index": 2,
    }
    evidence = [
        {
            "chunk_id": "chunk_005",
            "page": 4,
            "char_start": 0,
            "char_end": 68,
            "text": "HTTPS is used to serve web pages over an encrypted TLS connection.",
            "similarity": 0.90,
        }
    ]
    result = detect_ambiguity(mcq, evidence)
    assert result["is_ambiguous"] is False
    assert result["flags"] == []


def test_verify_grounding_uses_option_claims_for_contradiction() -> None:
    """Optional option_claims are used for polarity/contradiction checks."""
    mcq = {
        "question_id": "q007",
        "question": "Which statement about Python tuples is accurate?",
        "options": ["Option A", "Option B"],
        "correct_index": 0,
        "option_claims": [
            "Tuples are mutable sequences in Python.",
            "Tuples are immutable sequences in Python.",
        ],
    }
    evidence = [
        {
            "chunk_id": "chunk_006",
            "page": 1,
            "char_start": 0,
            "char_end": 41,
            "text": "Tuples are immutable sequences in Python.",
            "similarity": 0.90,
        }
    ]
    result = verify_grounding(mcq, evidence)
    assert result["grounding_status"] == "unsupported"
    assert result["contradiction_detected"] is True
    assert "contradicted_by_evidence" in result["flags"]


def test_verify_grounding_selects_best_passage_from_multiple_evidence() -> None:
    """When multiple passages are returned, the strongest supporting passage wins."""
    mcq = {
        "question_id": "q008",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }
    evidence = [
        {
            "chunk_id": "chunk_007",
            "page": 1,
            "char_start": 0,
            "char_end": 44,
            "text": "Python supports several collection types.",
            "similarity": 0.60,
        },
        {
            "chunk_id": "chunk_008",
            "page": 2,
            "char_start": 0,
            "char_end": 41,
            "text": "Tuples are immutable sequences in Python.",
            "similarity": 0.88,
        },
    ]
    result = verify_grounding(mcq, evidence)
    assert result["grounding_status"] == "supported"
    assert result["best_evidence"]["chunk_id"] == "chunk_008"


def test_baseline_grounding_does_not_mark_conflicting_claims_as_supported() -> None:
    """Both 'Tuples are immutable.' and 'Tuples are mutable.' stay needs_review."""
    source_passage = {
        "chunk_id": "chunk_101",
        "page": 2,
        "char_start": 10,
        "char_end": 51,
        "text": "Tuples are immutable sequences in Python.",
        "similarity": 0.88,
    }
    mock_index = {"pages": [{"page": 2, "text": "..."}], "chunks": [source_passage], "embeddings": None}

    claim_true = {
        "question_id": "q_imm",
        "question": "Which statement about Python tuples is true?",
        "options": [
            "Tuples are immutable.",
            "Tuples are dynamically resized arrays.",
            "Tuples require keys.",
            "Tuples are unhashable.",
        ],
        "correct_index": 0,
    }
    claim_false = {
        "question_id": "q_mut",
        "question": "Which statement about Python tuples is true?",
        "options": [
            "Tuples are mutable.",
            "Tuples are dynamically resized arrays.",
            "Tuples require keys.",
            "Tuples are unhashable.",
        ],
        "correct_index": 0,
    }

    with patch("core.retrieval.retrieve_evidence", return_value=[source_passage]) as mock_ret:
        res_true = baseline_grounding(claim_true, mock_index)
        res_false = baseline_grounding(claim_false, mock_index)

    assert mock_ret.call_count == 2
    for res, expected_ans in (
        (res_true, "Tuples are immutable."),
        (res_false, "Tuples are mutable."),
    ):
        assert res["grounding_status"] == "needs_review"
        assert res["needs_review"] is True
        assert res["retrieval_score"] == 0.88
        assert res["marked_answer"] == expected_ans
        assert len(res["evidence"]) == 1
        ev = res["evidence"][0]
        assert ev["chunk_id"] == "chunk_101"
        assert ev["page"] == 2
        assert ev["char_start"] == 10
        assert ev["char_end"] == 51
        assert ev["text"] == "Tuples are immutable sequences in Python."
        assert ev["similarity"] == 0.88
        assert "retrieval_only_baseline" in res["flags"]


def test_baseline_grounding_handles_empty_missing_and_failing_retrieval() -> None:
    """Missing index, empty retrieval, and retrieval errors return needs_review gracefully."""
    mcq = {
        "question_id": "q_edge",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }

    missing_res = baseline_grounding(mcq, None)
    assert missing_res["grounding_status"] == "needs_review"
    assert missing_res["needs_review"] is True
    assert missing_res["retrieval_score"] is None
    assert missing_res["evidence"] == []
    assert "missing_document_index" in missing_res["flags"]

    with patch("core.retrieval.retrieve_evidence", return_value=[]):
        empty_res = baseline_grounding(mcq, {"pages": [], "chunks": [], "embeddings": None})
    assert empty_res["grounding_status"] == "needs_review"
    assert empty_res["needs_review"] is True
    assert empty_res["retrieval_score"] is None
    assert empty_res["evidence"] == []
    assert "no_evidence_found" in empty_res["flags"]

    with patch("core.retrieval.retrieve_evidence", side_effect=RuntimeError("model load error")):
        err_res = baseline_grounding(mcq, {"pages": [], "chunks": [], "embeddings": None})
    assert err_res["grounding_status"] == "needs_review"
    assert err_res["needs_review"] is True
    assert err_res["retrieval_score"] is None
    assert err_res["evidence"] == []
    assert "retrieval_failed" in err_res["flags"]


def test_baseline_grounding_real_retrieval_smoke() -> None:
    """Integration smoke test with Member 2's retrieval when implemented."""
    mcq = {
        "question_id": "q_smoke",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }
    try:
        index = core_retrieval.build_document_index(
            [{"page": 1, "text": "Tuples are immutable sequences in Python."}]
        )
    except NotImplementedError:
        pytest.skip("Member 2 build_document_index/retrieve_evidence is not implemented yet.")

    result = baseline_grounding(mcq, index)
    assert result["grounding_status"] == "needs_review"
    assert result["needs_review"] is True
