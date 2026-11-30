"""Combined MCQ verification coordinator module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from typing import Any

from core import retrieval as core_retrieval
from core.distractor import analyze_distractors
from core.grounding import detect_ambiguity, verify_grounding
from core.recommendations import generate_recommendations
from core.validation import validate_mcq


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
    document_index: dict[str, Any],
) -> dict[str, Any]:
    """Run the end-to-end verification pipeline for a single MCQ.

    Args:
        mcq: MCQ dictionary matching the Shared MCQ Data Contract.
        document_index: Document index built by core.retrieval.build_document_index().

    Returns:
        Verification result dictionary matching the Shared Verification Result Contract.
    """
    validation = validate_mcq(mcq)
    question_id = str(mcq.get("question_id", "")) if isinstance(mcq, dict) else ""
    question = str(mcq.get("question", "")) if isinstance(mcq, dict) else ""

    if not validation["is_valid"]:
        flags = list(validation["flags"])
        return {
            "question_id": question_id,
            "question": question,
            "correct_answer": "",
            "grounding_status": "unsupported",
            "retrieval_score": 0.0,
            "evidence": [],
            "distractors": [],
            "distractor_quality": 0.0,
            "flags": flags,
            "recommendations": generate_recommendations(flags),
            "needs_review": True,
        }

    options = mcq["options"]
    correct_index = mcq["correct_index"]
    correct_answer = str(options[correct_index])

    option_claims = mcq.get("option_claims")
    if isinstance(option_claims, list) and len(option_claims) == len(options):
        retrieval_query = str(option_claims[correct_index])
    else:
        retrieval_query = f"{question} {correct_answer}".strip()

    evidence = core_retrieval.retrieve_evidence(
        retrieval_query,
        document_index,
        top_k=3,
    )

    grounding = verify_grounding(mcq, evidence)
    ambiguity = detect_ambiguity(mcq, evidence)
    distractor_analysis = analyze_distractors(mcq, evidence)

    flags = _merge_flags(
        validation["flags"],
        grounding["flags"],
        ambiguity["flags"],
        distractor_analysis["flags"],
    )

    grounding_status = grounding["grounding_status"]
    if ambiguity["is_ambiguous"] and grounding_status == "supported":
        grounding_status = "needs_review"

    needs_review = (
        grounding_status != "supported"
        or ambiguity["is_ambiguous"]
        or bool(flags)
        or distractor_analysis["distractor_quality"] < 50.0
    )

    return {
        "question_id": question_id,
        "question": question,
        "correct_answer": correct_answer,
        "grounding_status": grounding_status,
        "retrieval_score": grounding["retrieval_score"],
        "evidence": evidence,
        "distractors": distractor_analysis["distractors"],
        "distractor_quality": distractor_analysis["distractor_quality"],
        "flags": flags,
        "recommendations": generate_recommendations(flags),
        "needs_review": needs_review,
    }
