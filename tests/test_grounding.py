"""Unit tests for factual grounding and ambiguity detection in core.grounding.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from core.grounding import detect_ambiguity, verify_grounding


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
