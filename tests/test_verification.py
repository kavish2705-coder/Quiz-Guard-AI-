"""Unit tests for combined MCQ verification in core.verification.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

import json
from unittest.mock import patch

import numpy as np
import pytest

from core import retrieval as core_retrieval
from core.recommendations import generate_recommendations
from core.validation import (
    MAX_QUESTION_LENGTH,
    detect_duplicate_options,
    normalize_option,
    validate_mcq,
)
from core.verification import verify_mcq


def test_validate_mcq_returns_none_for_valid_contract() -> None:
    """Valid 4-option MCQ returns None without raising."""
    mcq = {
        "question_id": "q001",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }
    assert validate_mcq(mcq) is None


def test_validate_mcq_rejects_non_dict_and_missing_fields() -> None:
    """Non-dict inputs and missing required keys raise ValueError."""
    with pytest.raises(ValueError, match="dictionary"):
        validate_mcq(["not", "a", "dict"])  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="Missing required"):
        validate_mcq({"question_id": "q001", "question": "What?"})


def test_validate_mcq_rejects_invalid_and_boolean_indices() -> None:
    """Boolean or out-of-range correct_index values raise ValueError."""
    base = {
        "question_id": "q002",
        "question": "Is Python dynamically typed?",
        "options": ["Yes", "No", "Sometimes", "Never"],
    }

    for bad_index in (True, False, -1, 4, "1", None):
        mcq = {**base, "correct_index": bad_index}
        with pytest.raises(ValueError, match="correct_index"):
            validate_mcq(mcq)


def test_validate_mcq_rejects_blank_question_wrong_count_and_blank_options() -> None:
    """Blank question, option count != 4, and blank options raise ValueError."""
    with pytest.raises(ValueError, match="question"):
        validate_mcq(
            {
                "question_id": "q003",
                "question": "   ",
                "options": ["A", "B", "C", "D"],
                "correct_index": 0,
            }
        )

    with pytest.raises(ValueError, match="exactly 4"):
        validate_mcq(
            {
                "question_id": "q004",
                "question": "Pick one:",
                "options": ["A", "B", "C"],
                "correct_index": 0,
            }
        )

    with pytest.raises(ValueError, match="Option at index 2"):
        validate_mcq(
            {
                "question_id": "q005",
                "question": "Pick one:",
                "options": ["A", "B", "   ", "D"],
                "correct_index": 0,
            }
        )


def test_validate_mcq_enforces_input_length_limits() -> None:
    """Overly long question strings raise ValueError."""
    mcq = {
        "question_id": "q006",
        "question": "x" * (MAX_QUESTION_LENGTH + 1),
        "options": ["A", "B", "C", "D"],
        "correct_index": 0,
    }
    with pytest.raises(ValueError, match="maximum length"):
        validate_mcq(mcq)


def test_validate_mcq_validates_option_claims_alignment_and_allows_empty() -> None:
    """Aligned 4-item option_claims (including '' for unknown) pass; misaligned fail."""
    valid_mcq = {
        "question_id": "q007",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
        "option_claims": [
            "A list is immutable.",
            "A tuple is immutable.",
            "",
            "   ",
        ],
    }
    assert validate_mcq(valid_mcq) is None

    misaligned_mcq = {
        "question_id": "q008",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
        "option_claims": ["Only one claim", "Only two claims"],
    }
    with pytest.raises(ValueError, match="option_claims"):
        validate_mcq(misaligned_mcq)


def test_normalize_option_applies_nfkc_and_whitespace_preserving_case() -> None:
    """Unicode NFKC and whitespace normalization preserve case."""
    assert normalize_option("  Ｔｕｐｌｅ\u00a0  type  ") == "Tuple type"
    assert normalize_option("True") != normalize_option("true")


def test_detect_duplicate_options_catches_unicode_and_distractor_pair_duplicates() -> None:
    """Duplicates between two incorrect options (including NFKC/whitespace) are warned."""
    mcq = {
        "question_id": "q009",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "  Ｌｉｓｔ\u00a0 ", "Set", "List"],
        "correct_index": 0,
    }
    assert validate_mcq(mcq) is None
    warnings = detect_duplicate_options(mcq)
    assert len(warnings) == 1
    warning = warnings[0]
    assert warning["flag"] == "duplicate_option"
    assert warning["indices"] == (1, 3)
    assert warning["options"] == ("  Ｌｉｓｔ\u00a0 ", "List")
    assert warning["involves_correct"] is False


def test_detect_duplicate_options_flags_case_sensitive_code_separately() -> None:
    """Case-sensitive programming tokens are preserved and flagged as case_only_duplicate."""
    mcq = {
        "question_id": "q010",
        "question": "Which Python literal represents boolean truth?",
        "options": ["True", "true", "False", "None"],
        "correct_index": 0,
    }
    assert validate_mcq(mcq) is None
    warnings = detect_duplicate_options(mcq)
    assert len(warnings) == 1
    assert warnings[0]["flag"] == "case_only_duplicate"
    assert warnings[0]["indices"] == (0, 1)
    assert warnings[0]["options"] == ("True", "true")
    assert warnings[0]["involves_correct"] is True


def test_generate_recommendations_maps_deduplicates_and_includes_indices() -> None:
    """Known flags produce deduplicated, actionable recommendations with option indices."""
    distractors = [
        {"option_index": 0, "flags": ["length_imbalance"]},
        {"option_index": 3, "flags": ["unrelated"]},
    ]
    recs = generate_recommendations(
        ["unrelated", "unrelated", "contradicted_by_evidence", "length_imbalance"],
        distractors=distractors,
    )
    assert len(recs) == 3
    assert "option index: 3" in recs[0]
    assert any("contradict" in r.lower() for r in recs)
    assert any("option index: 0" in r for r in recs)
    assert generate_recommendations([]) == []


def test_verify_mcq_end_to_end_normal_mcq_and_json_serializable() -> None:
    """verify_mcq returns all 11 agreed fields, 3 distractors, and valid JSON."""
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
    mock_index = {"pages": [{"page": 1, "text": "..."}], "chunks": mock_evidence, "embeddings": np.zeros((1, 3))}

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
    assert "grounding_details" in result
    assert "ambiguity_details" in result
    assert result["question_id"] == "q001"
    assert result["correct_answer"] == "Tuple"
    assert result["grounding_status"] == "needs_review"
    assert result["needs_review"] is True
    assert result["retrieval_score"] == 0.89
    assert result["evidence"] == mock_evidence
    assert len(result["distractors"]) == 3
    assert {d["option_index"] for d in result["distractors"]} == {0, 2, 3}
    assert 0.0 <= result["distractor_quality"] <= 100.0
    json.dumps(result)


def test_verify_mcq_handles_invalid_mcq_without_calling_retrieval() -> None:
    """Malformed MCQ returns all 11 fields without calling retrieval."""
    invalid_mcq = {
        "question_id": "q_bad",
        "question": "",
        "options": ["Only one"],
        "correct_index": 5,
    }
    with patch("core.retrieval.retrieve_evidence") as mock_retrieve:
        result = verify_mcq(invalid_mcq, {"pages": [], "chunks": [], "embeddings": None})

    mock_retrieve.assert_not_called()
    assert result["grounding_status"] == "needs_review"
    assert result["retrieval_score"] is None
    assert result["evidence"] == []
    assert result["distractors"] == []
    assert result["needs_review"] is True
    assert "invalid_mcq_schema" in result["flags"]
    assert len(result["recommendations"]) >= 1
    json.dumps(result)


def test_verify_mcq_handles_duplicate_options_empty_evidence_and_model_failure() -> None:
    """Duplicate options, empty evidence, and retrieval failures are handled gracefully."""
    dup_mcq = {
        "question_id": "q_dup",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "List", "Set", "  List  "],
        "correct_index": 0,
    }

    with patch("core.retrieval.retrieve_evidence", return_value=[]):
        empty_res = verify_mcq(dup_mcq, {"pages": [], "chunks": [], "embeddings": np.zeros((0, 3))})

    assert empty_res["correct_answer"] == "Tuple"
    assert empty_res["evidence"] == []
    assert empty_res["retrieval_score"] is None
    assert len(empty_res["distractors"]) == 3
    assert "duplicate" in empty_res["flags"]
    assert "no_evidence_found" in empty_res["flags"]
    json.dumps(empty_res)

    with patch("core.retrieval.retrieve_evidence", side_effect=RuntimeError("model crashed")):
        fail_res = verify_mcq(dup_mcq, {"pages": [], "chunks": [], "embeddings": np.zeros((0, 3))})

    assert fail_res["grounding_status"] == "needs_review"
    assert fail_res["evidence"] == []
    assert fail_res["retrieval_score"] is None
    assert fail_res["needs_review"] is True
    assert "retrieval_failed" in fail_res["flags"]
    assert "insufficient_evidence" not in fail_res["flags"]
    json.dumps(fail_res)

    preview_res = verify_mcq(dup_mcq, {"pages": [], "chunks": [], "embeddings": None, "is_mock": True})
    assert preview_res["grounding_status"] == "needs_review"
    assert preview_res["is_mock"] is True
    assert "preview_document_index" in preview_res["flags"]
    assert "insufficient_evidence" not in preview_res["flags"]
    json.dumps(preview_res)


def test_verify_mcq_real_retrieval_smoke() -> None:
    """Smoke test with Member 2's real retrieval functions when available."""
    mcq = {
        "question_id": "q_smoke",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Elephant"],
        "correct_index": 1,
    }
    try:
        index = core_retrieval.build_document_index(
            [{"page": 1, "text": "Tuples are immutable sequences in Python."}]
        )
    except NotImplementedError:
        pytest.skip("Member 2 build_document_index/retrieve_evidence is not implemented yet.")

    result = verify_mcq(mcq, index)
    assert len(result["distractors"]) == 3
    assert result["grounding_status"] == "needs_review"
    json.dumps(result)


def test_verify_mcq_integrates_nli_and_overrides_supported_distractor() -> None:
    """Supported distractor ('String') triggers potentially_ambiguous while keeping correct_answer."""
    from types import SimpleNamespace
    import numpy as np

    mcq = {
        "question_id": "q_int_amb",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "String", "List", "Dictionary"],
        "correct_index": 0,
        "option_claims": [
            "Tuples are immutable.",
            "Strings are immutable.",
            "Lists are immutable.",
            "Dictionaries are immutable.",
        ],
    }
    ev = [
        {
            "chunk_id": "c_imm",
            "page": 1,
            "char_start": 0,
            "char_end": 68,
            "text": "Tuples and strings are immutable; lists and dictionaries are mutable.",
            "similarity": 0.92,
        }
    ]
    mock_index = {"pages": [{"page": 1, "text": ev[0]["text"]}], "chunks": ev, "embeddings": np.zeros((1, 3))}

    def _predict(pairs: list[tuple[str, str]]) -> np.ndarray:
        rows = []
        for _, hyp in pairs:
            if "Tuples" in hyp or "Strings" in hyp:
                rows.append([-4.0, 4.5, -0.5])
            else:
                rows.append([5.0, -2.5, -2.5])
        return np.array(rows, dtype=float)

    fake_model = SimpleNamespace(
        model=SimpleNamespace(
            config=SimpleNamespace(
                id2label={0: "contradiction", 1: "entailment", 2: "neutral"}
            )
        ),
        predict=_predict,
    )

    with (
        patch("core.retrieval.retrieve_evidence", return_value=ev),
        patch("core.grounding.get_nli_model", return_value=fake_model),
    ):
        result = verify_mcq(mcq, mock_index)

    assert result["correct_answer"] == "Tuple"
    assert result["grounding_status"] == "supported"
    assert result["needs_review"] is True
    assert "supported_distractor" in result["flags"]
    assert "multiple_supported_options" in result["flags"]
    by_opt = {d["option"]: d for d in result["distractors"]}
    assert by_opt["String"]["classification"] == "potentially_ambiguous"
    assert "factually_supported" in by_opt["String"]["flags"]
    assert any("option index: 1" in r for r in result["recommendations"])
    json.dumps(result)


def test_verify_mcq_contradicted_marked_answer_and_conflicting_evidence() -> None:
    """Contradicted marked answer and conflicting evidence both trigger needs_review."""
    from types import SimpleNamespace
    import numpy as np

    mcq = {
        "question_id": "q_con",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 0,
        "option_claims": [
            "Lists are immutable.",
            "Tuples are immutable.",
            "Dictionaries are immutable.",
            "Sets are immutable.",
        ],
    }
    ev_1 = {"chunk_id": "c1", "page": 1, "char_start": 0, "char_end": 20, "text": "Lists are mutable.", "similarity": 0.90}
    ev_2 = {"chunk_id": "c2", "page": 2, "char_start": 0, "char_end": 22, "text": "Lists are immutable.", "similarity": 0.85}
    mock_index = {"pages": [], "chunks": [ev_1, ev_2], "embeddings": np.zeros((2, 3))}

    con_model = SimpleNamespace(
        model=SimpleNamespace(config=SimpleNamespace(id2label={0: "contradiction", 1: "entailment", 2: "neutral"})),
        predict=lambda pairs: np.array([[5.0, -2.5, -2.5] for _ in pairs], dtype=float),
    )
    with (
        patch("core.retrieval.retrieve_evidence", return_value=[ev_1]),
        patch("core.grounding.get_nli_model", return_value=con_model),
    ):
        con_res = verify_mcq(mcq, mock_index)
    assert con_res["grounding_status"] == "contradicted"
    assert con_res["needs_review"] is True
    assert "contradicted_by_evidence" in con_res["flags"]

    conflict_model = SimpleNamespace(
        model=SimpleNamespace(config=SimpleNamespace(id2label={0: "contradiction", 1: "entailment", 2: "neutral"})),
        predict=lambda pairs: np.array(
            [[5.0, -2.5, -2.5], [-4.0, 4.5, -0.5]] if len(pairs) == 2 else [[5.0, -2.5, -2.5] for _ in pairs],
            dtype=float,
        ),
    )
    with (
        patch("core.retrieval.retrieve_evidence", return_value=[ev_1, ev_2]),
        patch("core.grounding.get_nli_model", return_value=conflict_model),
    ):
        conf_res = verify_mcq(mcq, mock_index)
    assert conf_res["grounding_status"] == "needs_review"
    assert conf_res["needs_review"] is True
    assert "conflicting_evidence" in conf_res["flags"]
