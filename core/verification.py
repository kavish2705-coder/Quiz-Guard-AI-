"""Combined MCQ verification coordinator module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from typing import Any

from core.distractor import analyze_distractors
from core.grounding import baseline_grounding, detect_ambiguity, verify_grounding
from core.recommendations import generate_recommendations
from core.validation import detect_duplicate_options, validate_mcq


def _merge_flags(*flag_lists: list[str]) -> list[str]:
    """Merge flag lists while preserving order and removing duplicates."""
    merged: list[str] = []
    seen: set[str] = set()
    for flags in flag_lists:
        for flag in flags:
            if flag not in seen:
                seen.add(flag)
                merged.append(flag)
    return merged


def verify_mcq(
    mcq: dict[str, Any],
    document_index: dict[str, Any] | None,
) -> dict[str, Any]:
    """Run the end-to-end verification pipeline for a single MCQ.

    Pipeline:
        1. Validate MCQ structure.
        2. Retrieve evidence via ``baseline_grounding``.
        3. Analyze all three distractors.
        4. Calculate average distractor quality.
        5. Collect warning flags.
        6. Generate deduplicated recommendations.
        7. Determine ``needs_review`` status.
        8. Return JSON-serializable Shared Verification Result Contract dict.

    Args:
        mcq: MCQ dictionary matching the Shared MCQ Data Contract.
        document_index: Document index built by ``build_document_index()``, or None.

    Returns:
        Verification result dictionary matching the Shared Verification Result Contract.
    """
    question_id = str(mcq.get("question_id", "")) if isinstance(mcq, dict) else ""
    question = str(mcq.get("question", "")) if isinstance(mcq, dict) else ""

    try:
        validate_mcq(mcq)
    except ValueError as exc:
        flags = ["invalid_mcq_schema"]
        return {
            "question_id": question_id,
            "question": question,
            "correct_answer": "",
            "grounding_status": "needs_review",
            "retrieval_score": None,
            "evidence": [],
            "distractors": [],
            "distractor_quality": 0.0,
            "flags": flags,
            "recommendations": [str(exc)],
            "needs_review": True,
        }

    options: list[str] = mcq["options"]
    correct_index: int = int(mcq["correct_index"])
    correct_answer = str(options[correct_index])

    duplicate_warnings = detect_duplicate_options(mcq)
    validation_flags = [
        "duplicate" if w["flag"] == "duplicate_option" else w["flag"]
        for w in duplicate_warnings
    ]

    baseline_result = baseline_grounding(mcq, document_index, top_k=3)
    evidence: list[dict[str, Any]] = baseline_result["evidence"]

    grounding_result = verify_grounding(mcq, evidence)
    ambiguity_result = detect_ambiguity(
        mcq,
        evidence,
        document_index=document_index,
        marked_grounding=grounding_result,
    )

    supported_distractor_indices = {
        item["option_index"] for item in ambiguity_result["ambiguous_options"]
    }
    distractor_result = analyze_distractors(
        mcq,
        evidence,
        supported_option_indices=supported_distractor_indices,
    )
    distractors: list[dict[str, Any]] = distractor_result["distractors"]
    distractor_quality = float(distractor_result["distractor_quality"])

    per_distractor_flags = [
        flag for d in distractors for flag in d.get("flags", [])
    ]
    flags = _merge_flags(
        validation_flags,
        baseline_result["flags"] if not evidence else [],
        grounding_result["flags"],
        ambiguity_result["flags"],
        distractor_result["flags"],
        per_distractor_flags,
    )

    recommendations = generate_recommendations(flags, distractors=distractors)
    needs_review = bool(
        grounding_result["needs_review"]
        or ambiguity_result["is_ambiguous"]
        or ambiguity_result["partially_evaluated"]
        or distractor_result["needs_review"]
        or flags
    )

    raw_score = grounding_result["retrieval_score"]
    retrieval_score = float(raw_score) if raw_score is not None else None

    return {
        "question_id": question_id,
        "question": question,
        "correct_answer": correct_answer,
        "grounding_status": str(grounding_result["grounding_status"]),
        "retrieval_score": retrieval_score,
        "evidence": evidence,
        "distractors": distractors,
        "distractor_quality": distractor_quality,
        "flags": flags,
        "recommendations": recommendations,
        "needs_review": needs_review,
    }
