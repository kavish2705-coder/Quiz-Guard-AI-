"""Improvement recommendation generator module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

_FLAG_RECOMMENDATIONS: dict[str, str] = {
    "invalid_mcq_schema": "Provide a valid MCQ dictionary matching the shared MCQ data contract.",
    "missing_question_id": "Add a non-empty 'question_id' identifier for tracking.",
    "empty_question": "Provide a clear, non-empty question stem.",
    "invalid_options": "Provide 'options' as a list of answer choices.",
    "insufficient_options": "Include at least two answer options (four recommended for MCQs).",
    "empty_option": "Remove or fill in any blank answer options.",
    "duplicate_options": "Replace duplicate or near-identical options with distinct distractors.",
    "invalid_correct_index": "Set 'correct_index' to a zero-based integer index.",
    "correct_index_out_of_bounds": "Ensure 'correct_index' points to a valid index in 'options'.",
    "invalid_option_claims": "Ensure 'option_claims' is a list of non-empty strings matching 'options' length.",
    "no_evidence_found": "Upload or reference source material covering this topic before verifying.",
    "contradicted_by_evidence": "Review the designated correct answer: retrieved evidence appears to contradict it.",
    "answer_not_explicitly_stated": "Verify that the designated answer is explicitly supported by the source text.",
    "weak_factual_support": "Strengthen or clarify the question and answer so they align directly with the source text.",
    "insufficient_evidence": "Add relevant source passages or revise the question to match the uploaded material.",
    "multiple_supported_options": "Revise the question stem or distractors so only one option is factually correct.",
    "weak_distractor": "Replace off-topic or implausible distractors with plausible domain-related alternatives.",
    "ambiguous_distractor": "Differentiate distractors that are too similar to the correct answer.",
    "option_parity_mismatch": "Adjust option lengths and phrasing so the correct answer does not stand out structurally.",
}


def generate_recommendations(flags: list[str]) -> list[str]:
    """Generate actionable improvement suggestions from verification flags.

    Args:
        flags: List of diagnostic flags produced during MCQ verification.

    Returns:
        List of human-readable improvement recommendations.
    """
    if not flags:
        return []

    recommendations: list[str] = []
    seen: set[str] = set()
    for flag in flags:
        rec = _FLAG_RECOMMENDATIONS.get(
            flag,
            f"Review diagnostic flag '{flag}' and revise the MCQ accordingly.",
        )
        if rec not in seen:
            seen.add(rec)
            recommendations.append(rec)

    return recommendations
