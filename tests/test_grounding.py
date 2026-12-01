"""Unit tests for factual grounding and ambiguity detection in core.grounding.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest

from core import retrieval as core_retrieval
from core.grounding import (
    baseline_grounding,
    detect_ambiguity,
    get_nli_model,
    verify_grounding,
)


def _mock_nli_model(
    predictions: list[list[float]],
    id2label: dict[int, str] | None = None,
) -> SimpleNamespace:
    """Create a lightweight fake CrossEncoder model with config.id2label."""
    labels = id2label or {0: "contradiction", 1: "entailment", 2: "neutral"}
    return SimpleNamespace(
        model=SimpleNamespace(config=SimpleNamespace(id2label=labels)),
        predict=lambda pairs: np.array(predictions, dtype=float),
    )


def test_verify_grounding_nli_entailment_contradiction_conflict_and_neutral() -> None:
    """Verify mocked NLI aggregation rules across all four outcomes."""
    mcq = {
        "question_id": "q_nli",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
        "option_claims": [
            "Lists are immutable sequences in Python.",
            "Tuples are immutable sequences in Python.",
            "Dictionaries are immutable.",
            "Sets are immutable.",
        ],
    }
    ev_1 = {
        "chunk_id": "c1",
        "page": 1,
        "char_start": 0,
        "char_end": 41,
        "text": "Tuples are immutable sequences in Python.",
        "similarity": 0.91,
    }
    ev_2 = {
        "chunk_id": "c2",
        "page": 2,
        "char_start": 0,
        "char_end": 39,
        "text": "Tuples are mutable sequences in Python.",
        "similarity": 0.87,
    }

    # 1. Strong entailment (id2label: 0=contradiction, 1=entailment, 2=neutral)
    ent_model = _mock_nli_model([[-4.0, 4.5, -0.5]])
    with patch("core.grounding.get_nli_model", return_value=ent_model):
        res_ent = verify_grounding(mcq, [ev_1])
    assert res_ent["grounding_status"] == "supported"
    assert res_ent["needs_review"] is False
    assert res_ent["entailment_score"] > 0.80
    assert res_ent["evidence_predictions"][0]["chunk_id"] == "c1"

    # 2. Strong contradiction
    con_model = _mock_nli_model([[5.2, -2.5, -2.7]])
    with patch("core.grounding.get_nli_model", return_value=con_model):
        res_con = verify_grounding(mcq, [ev_2])
    assert res_con["grounding_status"] == "contradicted"
    assert res_con["needs_review"] is True
    assert "contradicted_by_evidence" in res_con["flags"]

    # 3. Conflicting evidence (both strong entailment and strong contradiction preserved)
    conflict_model = _mock_nli_model([[-4.0, 4.5, -0.5], [5.2, -2.5, -2.7]])
    with patch("core.grounding.get_nli_model", return_value=conflict_model):
        res_conflict = verify_grounding(mcq, [ev_1, ev_2])
    assert res_conflict["grounding_status"] == "needs_review"
    assert res_conflict["needs_review"] is True
    assert "conflicting_evidence" in res_conflict["flags"]
    assert len(res_conflict["evidence_predictions"]) == 2

    # 4. Neutral / inadequate evidence
    neu_model = _mock_nli_model([[-2.0, -2.5, 5.0]])
    with patch("core.grounding.get_nli_model", return_value=neu_model):
        res_neu = verify_grounding(mcq, [ev_1])
    assert res_neu["grounding_status"] == "insufficient_evidence"
    assert res_neu["needs_review"] is True
    assert "insufficient_evidence" in res_neu["flags"]


def test_verify_grounding_respects_custom_id2label_and_pre_normalized_probs() -> None:
    """Custom id2label order and already-normalized probabilities are not double-softmaxed."""
    mcq = {
        "question_id": "q_order",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
        "option_claims": ["", "Tuples are immutable.", "", ""],
    }
    ev = {"chunk_id": "c1", "page": 1, "char_start": 0, "char_end": 21, "text": "Tuples are immutable.", "similarity": 0.9}
    # Reversed id2label order: 0=entailment, 1=neutral, 2=contradiction; already probs
    custom_model = _mock_nli_model(
        [[0.92, 0.05, 0.03]],
        id2label={0: "entailment", 1: "neutral", 2: "contradiction"},
    )
    with patch("core.grounding.get_nli_model", return_value=custom_model):
        res = verify_grounding(mcq, [ev])
    assert res["grounding_status"] == "supported"
    assert res["entailment_score"] == 0.92


def test_verify_grounding_handles_missing_claims_and_model_failures_gracefully() -> None:
    """Missing option_claims or NLI model failures fall back to needs_review."""
    ev = [{"chunk_id": "c1", "page": 1, "char_start": 0, "char_end": 21, "text": "Tuples are immutable.", "similarity": 0.9}]

    mcq_no_claims = {
        "question_id": "q_noclaim",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 1,
    }
    res_no_claim = verify_grounding(mcq_no_claims, ev)
    assert res_no_claim["grounding_status"] == "needs_review"
    assert res_no_claim["needs_review"] is True
    assert "missing_option_claim" in res_no_claim["flags"]

    mcq_with_claim = {**mcq_no_claims, "option_claims": ["", "Tuples are immutable.", "", ""]}
    with patch("core.grounding.get_nli_model", side_effect=RuntimeError("offline")):
        res_err = verify_grounding(mcq_with_claim, ev)
    assert res_err["grounding_status"] == "needs_review"
    assert res_err["needs_review"] is True
    assert "nli_unavailable" in res_err["flags"]


def test_verify_grounding_real_nli_model_smoke() -> None:
    """Smoke test using real cross-encoder/nli-deberta-v3-small for all 3 classes."""
    try:
        model = get_nli_model()
    except Exception as exc:
        pytest.skip(f"NLI model unavailable in current environment: {exc}")

    assert hasattr(model.model.config, "id2label")

    base_mcq = {
        "question_id": "q_nli_smoke",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "List", "Dictionary", "Set"],
        "correct_index": 0,
    }
    evidence = [
        {
            "chunk_id": "c_smoke",
            "page": 1,
            "char_start": 0,
            "char_end": 41,
            "text": "Tuples are immutable sequences in Python.",
            "similarity": 0.90,
        }
    ]

    ent_res = verify_grounding(
        {**base_mcq, "option_claims": ["Tuples are immutable.", "", "", ""]},
        evidence,
    )
    assert ent_res["grounding_status"] == "supported"

    con_res = verify_grounding(
        {**base_mcq, "option_claims": ["Tuples are mutable.", "", "", ""]},
        evidence,
    )
    assert con_res["grounding_status"] == "contradicted"

    neu_res = verify_grounding(
        {**base_mcq, "option_claims": ["Python was created by Guido van Rossum.", "", "", ""]},
        evidence,
    )
    assert neu_res["grounding_status"] == "insufficient_evidence"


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
    mock_index = {"pages": [{"page": 2, "text": "..."}], "chunks": [source_passage], "embeddings": np.zeros((1, 3))}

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
        empty_res = baseline_grounding(mcq, {"pages": [], "chunks": [], "embeddings": np.zeros((0, 3))})
    assert empty_res["grounding_status"] == "needs_review"
    assert empty_res["needs_review"] is True
    assert empty_res["retrieval_score"] is None
    assert empty_res["evidence"] == []
    assert "no_evidence_found" in empty_res["flags"]

    with patch("core.retrieval.retrieve_evidence", side_effect=RuntimeError("model load error")):
        err_res = baseline_grounding(mcq, {"pages": [], "chunks": [], "embeddings": np.zeros((0, 3))})
    assert err_res["grounding_status"] == "needs_review"
    assert err_res["needs_review"] is True
    assert err_res["retrieval_score"] is None
    assert err_res["evidence"] == []
    assert "retrieval_failed" in err_res["flags"]

    preview_res = baseline_grounding(mcq, {"pages": [], "chunks": [], "embeddings": None, "is_mock": True})
    assert preview_res["grounding_status"] == "needs_review"
    assert preview_res["needs_review"] is True
    assert preview_res["is_mock"] is True
    assert "preview_document_index" in preview_res["flags"]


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


def test_detect_ambiguity_flags_multiple_correct_answers_with_mock_nli() -> None:
    """'String' is flagged as an additional supported option alongside 'Tuple'."""
    mcq = {
        "question_id": "q_amb_1",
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

    # Mock NLI predict per hypothesis: Tuple/String entailment, List/Dict contradiction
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

    with patch("core.grounding.get_nli_model", return_value=fake_model):
        res = detect_ambiguity(mcq, ev)

    assert res["is_ambiguous"] is True
    assert res["multiple_correct_answers"] is True
    assert res["supported_option_indices"] == [0, 1]
    assert [o["option"] for o in res["ambiguous_options"]] == ["String"]
    assert "supported_distractor" in res["flags"]
    assert "multiple_supported_options" in res["flags"]
    assert res["partially_evaluated"] is False


def test_detect_ambiguity_flags_missing_claims_and_nli_failures() -> None:
    """Missing option_claims or NLI failures mark ambiguity_not_fully_evaluated."""
    mcq_partial = {
        "question_id": "q_amb_partial",
        "question": "Which Python data type is immutable?",
        "options": ["Tuple", "String", "List", "Dictionary"],
        "correct_index": 0,
        "option_claims": ["Tuples are immutable.", "", "Lists are immutable.", ""],
    }
    ev = [
        {
            "chunk_id": "c_imm",
            "page": 1,
            "char_start": 0,
            "char_end": 68,
            "text": "Tuples and strings are immutable; lists and dictionaries are mutable.",
            "similarity": 0.90,
        }
    ]
    with patch("core.grounding.get_nli_model", side_effect=RuntimeError("offline")):
        res = detect_ambiguity(mcq_partial, ev)

    assert res["partially_evaluated"] is True
    assert "ambiguity_not_fully_evaluated" in res["flags"]


def test_detect_ambiguity_real_nli_model_smoke() -> None:
    """Smoke test real CrossEncoder NLI on the Tuple/String/List/Dictionary example."""
    try:
        get_nli_model()
    except Exception as exc:
        pytest.skip(f"NLI model unavailable: {exc}")

    mcq = {
        "question_id": "q_amb_real",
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
    res = detect_ambiguity(mcq, ev)
    assert res["is_ambiguous"] is True
    assert 1 in res["supported_option_indices"]
    assert any(opt["option"] == "String" for opt in res["ambiguous_options"])


def test_detect_ambiguity_single_supported_distractor_does_not_flag_multiple() -> None:
    """Bug 5: When marked A is contradicted and only B is supported, do not flag multiple_supported_options."""
    mcq = {
        "question_id": "q_bug5",
        "question": "Which Python data type is immutable?",
        "options": ["List", "Tuple", "Dictionary", "Set"],
        "correct_index": 0,  # Contradicted
        "option_claims": [
            "Lists are immutable.",
            "Tuples are immutable.",
            "Dictionaries are immutable.",
            "Sets are immutable.",
        ],
    }
    ev = [
        {
            "chunk_id": "c_b5",
            "page": 1,
            "char_start": 0,
            "char_end": 41,
            "text": "Tuples are immutable; lists, dicts, and sets are mutable.",
            "similarity": 0.90,
        }
    ]

    def _predict(pairs: list[tuple[str, str]]) -> np.ndarray:
        rows = []
        for _, hyp in pairs:
            if "Tuples" in hyp:
                rows.append([-4.0, 4.5, -0.5])
            else:
                rows.append([5.0, -2.5, -2.5])
        return np.array(rows, dtype=float)

    fake_model = SimpleNamespace(
        model=SimpleNamespace(config=SimpleNamespace(id2label={0: "contradiction", 1: "entailment", 2: "neutral"})),
        predict=_predict,
    )
    with patch("core.grounding.get_nli_model", return_value=fake_model):
        res = detect_ambiguity(mcq, ev)

    assert res["is_ambiguous"] is True
    assert res["multiple_correct_answers"] is False
    assert res["supported_option_indices"] == [1]
    assert "supported_distractor" in res["flags"]
    assert "multiple_supported_options" not in res["flags"]


def test_verify_grounding_complex_reasoning_caution_sets_needs_review_and_reason() -> None:
    """Bug 6: complex_reasoning_caution sets needs_review=True and includes a review reason."""
    mcq = {
        "question_id": "q_bug6",
        "question": "What does print(2 + 2) output?",
        "options": ["4", "5", "22", "Error"],
        "correct_index": 0,
        "option_claims": ["print(2 + 2) outputs 4.", "", "", ""],
    }
    ev = [{"chunk_id": "c_b6", "page": 1, "char_start": 0, "char_end": 23, "text": "print(2 + 2) outputs 4.", "similarity": 0.95}]
    fake_model = _mock_nli_model([[-4.0, 4.5, -0.5]])
    with patch("core.grounding.get_nli_model", return_value=fake_model):
        res = verify_grounding(mcq, ev)

    assert res["grounding_status"] == "supported"
    assert "complex_reasoning_caution" in res["flags"]
    assert res["needs_review"] is True
    assert len(res["review_reasons"]) >= 1
