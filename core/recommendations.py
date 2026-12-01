"""Improvement recommendation generator module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from typing import Any

_FLAG_RECOMMENDATIONS: dict[str, str] = {
    "invalid_mcq_schema": "Fix the MCQ structure to match the 4-option contract before verification.",
    "unrelated": "Replace unrelated distractor(s) with plausible options from the same domain.",
    "weak_distractor": "Strengthen weak distractor(s) so all incorrect options are plausible.",
    "duplicate": "Replace duplicate option(s) with distinct distractors.",
    "duplicate_option": "Replace duplicate option(s) with distinct distractors.",
    "duplicate_options": "Replace duplicate option(s) with distinct distractors.",
    "case_only_duplicate": "Review options that differ only by letter case to ensure the distinction is intentional.",
    "potentially_equivalent": "Review distractor(s) that are highly similar to the marked answer to avoid ambiguity.",
    "ambiguous_distractor": "Differentiate distractors that closely resemble the marked correct answer.",
    "human_review_required": "Human review required to confirm there is only one valid answer.",
    "length_imbalance": "Adjust option lengths so the correct answer does not stand out by word or character count.",
    "option_parity_mismatch": "Balance option lengths across all four choices.",
    "structural_mismatch": "Align capitalization, punctuation, and format across all four options.",
    "insufficient_evidence": "Provide source material that directly covers this question before approving.",
    "no_evidence_found": "No matching source passages were retrieved; verify against the source document.",
    "missing_document_index": "Build or upload a document index before running verification.",
    "preview_document_index": "Reprocess the source document with the live embedding index before running verification.",
    "tfidf_degraded_mode": "Semantic embedding model is unavailable; distractor scores used lexical TF-IDF fallback and require manual review.",
    "retrieval_unavailable": "Evidence retrieval service is unavailable; perform manual source review.",
    "retrieval_failed": "Evidence retrieval failed; retry or inspect the source document.",
    "retrieval_only_baseline": "Retrieval-only mode: manually verify factual correctness against the retrieved passage(s).",
    "contradicted_by_evidence": "Review the marked answer: retrieved evidence appears to contradict it.",
    "conflicting_evidence": "Review conflicting source passages that show both entailment and contradiction.",
    "missing_option_claim": "Supply declarative 'option_claims' for all options to enable full NLI verification.",
    "nli_unavailable": "NLI model is unavailable; review factual grounding manually.",
    "supported_distractor": "Revise or replace distractor(s) that are factually supported by the source material.",
    "factually_supported": "Revise or replace distractor(s) that are factually supported by the source material.",
    "multiple_supported_options": "Revise the question stem or distractors because multiple options are supported.",
    "ambiguity_not_fully_evaluated": "Supply complete option_claims and ensure NLI/retrieval availability to fully check ambiguity.",
    "ambiguous_question": "Clarify the question stem so only one option is defensible.",
}


def _indices_for_flag(
    flag: str,
    distractors: list[dict[str, Any]] | None,
) -> list[int]:
    """Collect option_index values from distractors carrying the given flag."""
    if not distractors:
        return []
    alias_map = {
        "duplicate_options": {"duplicate", "duplicate_option"},
        "weak_distractor": {"unrelated"},
        "ambiguous_distractor": {"potentially_equivalent", "factually_supported"},
        "supported_distractor": {"factually_supported"},
        "option_parity_mismatch": {"length_imbalance"},
    }
    targets = {flag} | alias_map.get(flag, set())
    indices: list[int] = []
    for d in distractors:
        d_flags = set(d.get("flags", []))
        if d_flags & targets and "option_index" in d:
            indices.append(int(d["option_index"]))
    return indices


def generate_recommendations(
    flags: list[str],
    distractors: list[dict[str, Any]] | None = None,
) -> list[str]:
    """Generate actionable, deduplicated recommendations from verification flags.

    Args:
        flags: List of diagnostic flag codes produced during MCQ verification.
        distractors: Optional list of distractor analysis dicts to include
            relevant ``option_index`` references.

    Returns:
        Deduplicated list of human-readable recommendations preserving order.
    """
    if not flags:
        return []

    recommendations: list[str] = []
    seen: set[str] = set()

    for flag in flags:
        base_msg = _FLAG_RECOMMENDATIONS.get(
            flag,
            f"Review diagnostic flag '{flag}' and inspect the MCQ.",
        )
        indices = _indices_for_flag(flag, distractors)
        if indices:
            idx_label = ", ".join(str(i) for i in indices)
            msg = f"{base_msg} (option index: {idx_label})"
        else:
            msg = base_msg

        if msg not in seen:
            seen.add(msg)
            recommendations.append(msg)

    return recommendations
