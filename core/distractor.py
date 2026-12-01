"""Distractor plausibility and quality scoring module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from collections import Counter
import math
import re
import statistics
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from core import embeddings as core_embeddings
from core.validation import detect_duplicate_options, normalize_option, validate_mcq

RELEVANCE_UNRELATED_THRESHOLD = 0.25
ANSWER_EQUIVALENCE_THRESHOLD = 0.92
TARGET_ANSWER_SIMILARITY = 0.65

# Finalized weighted scoring configuration (sum == 1.00)
DISTRACTOR_WEIGHTS: dict[str, float] = {
    "relevance": 0.30,
    "similarity_quality": 0.30,
    "length_parity": 0.15,
    "structural_parity": 0.15,
    "uniqueness": 0.10,
}

# Configurable parity thresholds and penalties (0-100 scale)
LENGTH_PARITY_THRESHOLD = 50.0
STRUCTURAL_PARITY_THRESHOLD = 70.0
FORMAT_MISMATCH_PENALTY = 45.0
PUNCTUATION_MISMATCH_PENALTY = 20.0
CAPITALIZATION_MISMATCH_PENALTY = 15.0

STRONG_SCORE_THRESHOLD = 75.0
NEEDS_IMPROVEMENT_THRESHOLD = 50.0

_NUMERIC_RE = re.compile(r"^[+-]?\d+(?:,\d{3})*(?:\.\d+)?%?$")
_CODE_SYNTAX_RE = re.compile(
    r"(?:`[^`]+`|\(\)|\[[^\]]*\]|\{[^}]*\}|::|->|=>|==|!=|<=|>=|_[a-zA-Z0-9]+|[a-z][A-Z][a-zA-Z0-9]*|\b(?:def|class|lambda|return|import|None|True|False)\b)"
)


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    """Clamp a floating-point value to [low, high]."""
    return float(max(low, min(high, value)))


def _encode_batch(texts: list[str]) -> tuple[np.ndarray, bool]:
    """Batch-encode texts via Member 2's encode_text, with TF-IDF fallback if unavailable."""
    try:
        vectors = np.asarray(core_embeddings.encode_text(texts), dtype=float)
        if (
            vectors.ndim == 2
            and vectors.shape[0] == len(texts)
            and vectors.shape[1] > 0
            and np.isfinite(vectors).all()
        ):
            return vectors, True
    except (NotImplementedError, RuntimeError, OSError, ValueError):
        pass

    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
    vectors = vectorizer.fit_transform(texts).toarray()
    return vectors, False


def _similarity_quality(answer_similarity: float) -> float:
    """Compute moderate answer-relatedness quality around target 0.65 (0-100)."""
    raw = 1.0 - abs(answer_similarity - TARGET_ANSWER_SIMILARITY) / TARGET_ANSWER_SIMILARITY
    return round(100.0 * _clamp(raw, 0.0, 1.0), 2)


def _word_count(text: str) -> int:
    """Count whitespace-delimited words after normalization."""
    return len(normalize_option(text).split())


def compute_length_parity(options: list[str]) -> list[float]:
    """Compute 0-100 length parity scores for all options against the median."""
    word_counts = [_word_count(opt) for opt in options]
    if all(wc == 1 for wc in word_counts):
        lengths = [len(normalize_option(opt)) for opt in options]
    else:
        lengths = word_counts

    median_len = float(statistics.median(lengths))
    scores: list[float] = []
    for length in lengths:
        if median_len <= 0 and length <= 0:
            ratio = 1.0
        else:
            smaller = min(float(length), median_len)
            larger = max(float(length), median_len)
            ratio = smaller / larger if larger > 0 else 1.0
        scores.append(round(100.0 * _clamp(ratio, 0.0, 1.0), 2))
    return scores


def classify_option_format(text: str) -> str:
    """Classify an option into numeric, code_like, sentence_like, or short_text."""
    cleaned = normalize_option(text)
    if _NUMERIC_RE.match(cleaned):
        return "numeric"
    if _CODE_SYNTAX_RE.search(cleaned):
        return "code_like"
    if cleaned.endswith((".", "!", "?")) or _word_count(cleaned) >= 5:
        return "sentence_like"
    return "short_text"


def _capitalization_style(text: str) -> str:
    """Identify coarse capitalization style for non-code, non-numeric text."""
    cleaned = normalize_option(text)
    alpha_chars = [ch for ch in cleaned if ch.isalpha()]
    if not alpha_chars:
        return "neutral"
    if cleaned.isupper():
        return "upper"
    if cleaned[0].isupper():
        return "capitalized"
    return "lowercase"


def _has_terminal_punctuation(text: str) -> bool:
    """Check whether text ends with sentence-terminal punctuation."""
    return normalize_option(text).endswith((".", "!", "?"))


def compute_structural_parity(
    options: list[str],
    correct_index: int,
    *,
    format_penalty: float = FORMAT_MISMATCH_PENALTY,
    punctuation_penalty: float = PUNCTUATION_MISMATCH_PENALTY,
    capitalization_penalty: float = CAPITALIZATION_MISMATCH_PENALTY,
) -> tuple[list[float], list[str]]:
    """Compute 0-100 structural parity scores and detected formats for all options."""
    formats = [classify_option_format(opt) for opt in options]
    format_counts = Counter(formats)
    top_format, top_count = format_counts.most_common(1)[0]
    majority_format = (
        formats[correct_index]
        if list(format_counts.values()).count(top_count) > 1
        else top_format
    )

    punct_counts = Counter(_has_terminal_punctuation(opt) for opt in options)
    majority_punct = punct_counts.most_common(1)[0][0]

    cap_styles = [
        _capitalization_style(opt)
        for opt, fmt in zip(options, formats)
        if fmt in ("short_text", "sentence_like")
    ]
    majority_cap = Counter(cap_styles).most_common(1)[0][0] if cap_styles else "neutral"

    scores: list[float] = []
    for opt, fmt in zip(options, formats):
        score = 100.0
        if fmt != majority_format:
            score -= format_penalty

        if fmt not in ("code_like", "numeric"):
            if _has_terminal_punctuation(opt) != majority_punct:
                score -= punctuation_penalty
            cap = _capitalization_style(opt)
            if majority_cap != "neutral" and cap != "neutral" and cap != majority_cap:
                score -= capitalization_penalty

        scores.append(round(_clamp(score / 100.0, 0.0, 1.0) * 100.0, 2))

    return scores, formats


def compute_weighted_distractor_score(component_scores: dict[str, float]) -> float:
    """Compute the finalized weighted distractor quality score (0-100).

    Validates that every required component is a finite numeric value in [0, 100].
    """
    if not isinstance(component_scores, dict):
        raise ValueError("component_scores must be a dictionary.")

    total = 0.0
    for key, weight in DISTRACTOR_WEIGHTS.items():
        if key not in component_scores:
            raise ValueError(f"Missing component score: '{key}'.")
        val = component_scores[key]
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise ValueError(f"Component '{key}' must be numeric, got {type(val).__name__}.")
        numeric = float(val)
        if not math.isfinite(numeric) or numeric < 0.0 or numeric > 100.0:
            raise ValueError(
                f"Component '{key}' must be a finite score between 0 and 100, got {val}."
            )
        total += numeric * weight

    return round(float(total), 2)


def classify_distractor(score: float, flags: list[str] | None = None) -> str:
    """Classify a distractor using critical overrides first, then score thresholds."""
    flag_set = set(flags or [])
    if "duplicate" in flag_set:
        return "duplicate"
    if "potentially_equivalent" in flag_set or "factually_supported" in flag_set:
        return "potentially_ambiguous"
    if score >= STRONG_SCORE_THRESHOLD:
        return "strong"
    if score >= NEEDS_IMPROVEMENT_THRESHOLD:
        return "needs_improvement"
    return "weak"


def _build_distractor_recommendation(
    option: str,
    classification: str,
    flags: list[str],
) -> str:
    """Generate a concise recommendation for a single distractor."""
    if classification == "duplicate":
        return f"Replace duplicate option {option!r} with a distinct plausible distractor."
    if classification == "potentially_ambiguous":
        return (
            f"Human review required: {option!r} may be equivalent to the correct answer "
            "or factually supported by the source material."
        )
    if "unrelated" in flags:
        return f"Replace off-topic distractor {option!r} with a domain-relevant alternative."
    if "length_imbalance" in flags:
        return f"Adjust the length of {option!r} to match the other options."
    if "structural_mismatch" in flags:
        return f"Align the format and punctuation of {option!r} with the other options."
    if "case_only_duplicate" in flags:
        return f"Confirm whether case-only difference for {option!r} is intentional."
    if classification == "needs_improvement":
        return f"Refine {option!r} to improve domain relevance and parity with the answer."
    return f"Distractor {option!r} is well-formed and plausible."


def analyze_distractors(
    mcq: dict[str, Any],
    evidence: list[dict[str, Any]],
    *,
    length_threshold: float = LENGTH_PARITY_THRESHOLD,
    structural_threshold: float = STRUCTURAL_PARITY_THRESHOLD,
    supported_option_indices: set[int] | list[int] | None = None,
) -> dict[str, Any]:
    """Evaluate all three distractors with weighted heuristic scoring and overrides.

    Args:
        mcq: Validated MCQ dictionary.
        evidence: Retrieved evidence passages from core.retrieval.
        length_threshold: Configurable threshold below which length imbalance is flagged.
        structural_threshold: Configurable threshold below which structural mismatch is flagged.

    Returns:
        Dictionary containing three distractor dictionaries, overall
        ``distractor_quality``, ``used_member2_encoder``, ``needs_review``, and ``flags``.
    """
    validate_mcq(mcq)

    question = str(mcq["question"])
    options: list[str] = mcq["options"]
    correct_index: int = int(mcq["correct_index"])
    correct_answer = options[correct_index]

    source_context = " ".join(
        str(ev.get("text", "")).strip() for ev in evidence if str(ev.get("text", "")).strip()
    ).strip()

    batch_texts = [
        normalize_option(question),
        normalize_option(correct_answer),
        *(normalize_option(opt) for opt in options),
    ]
    has_context = bool(source_context)
    if has_context:
        batch_texts.append(normalize_option(source_context))

    vectors, used_member2_encoder = _encode_batch(batch_texts)
    sim_matrix = cosine_similarity(vectors)

    length_scores = compute_length_parity(options)
    structural_scores, option_formats = compute_structural_parity(options, correct_index)
    duplicate_warnings = detect_duplicate_options(mcq)

    exact_dup_indices: set[int] = set()
    case_dup_indices: set[int] = set()
    for warning in duplicate_warnings:
        i, j = warning["indices"]
        if warning["flag"] == "duplicate_option":
            exact_dup_indices.update((i, j))
        elif warning["flag"] == "case_only_duplicate":
            case_dup_indices.update((i, j))

    question_idx = 0
    answer_idx = 1
    context_idx = 6 if has_context else None

    distractor_results: list[dict[str, Any]] = []
    overall_flags: list[str] = []

    def _add_overall_flag(flag: str) -> None:
        if flag not in overall_flags:
            overall_flags.append(flag)

    supported_set = set(supported_option_indices or ())
    for idx, option in enumerate(options):
        if idx == correct_index:
            continue

        opt_row = 2 + idx
        question_sim = float(sim_matrix[opt_row, question_idx])
        answer_sim = float(sim_matrix[opt_row, answer_idx])
        context_sim = (
            float(sim_matrix[opt_row, context_idx]) if context_idx is not None else None
        )

        raw_relevance = (
            0.5 * question_sim + 0.5 * context_sim
            if context_sim is not None
            else question_sim
        )
        relevance_score = round(100.0 * _clamp(raw_relevance, 0.0, 1.0), 2)
        sim_quality = _similarity_quality(answer_sim)
        length_parity = float(length_scores[idx])
        structural_parity = float(structural_scores[idx])

        option_flags: list[str] = []
        if raw_relevance < RELEVANCE_UNRELATED_THRESHOLD:
            option_flags.append("unrelated")
            _add_overall_flag("weak_distractor")
        if idx in supported_set:
            option_flags.append("factually_supported")
            option_flags.append("human_review_required")
            _add_overall_flag("ambiguous_distractor")
        if answer_sim > ANSWER_EQUIVALENCE_THRESHOLD:
            option_flags.append("potentially_equivalent")
            if "human_review_required" not in option_flags:
                option_flags.append("human_review_required")
            _add_overall_flag("ambiguous_distractor")
        if length_parity < length_threshold:
            option_flags.append("length_imbalance")
            _add_overall_flag("option_parity_mismatch")
        if structural_parity < structural_threshold:
            option_flags.append("structural_mismatch")
            _add_overall_flag("structural_mismatch")

        if idx in exact_dup_indices:
            uniqueness_score = 0.0
            option_flags.append("duplicate")
            _add_overall_flag("duplicate_options")
        elif idx in case_dup_indices:
            uniqueness_score = 50.0
            option_flags.append("case_only_duplicate")
            _add_overall_flag("case_only_duplicate")
        elif answer_sim > ANSWER_EQUIVALENCE_THRESHOLD:
            uniqueness_score = 40.0
        else:
            uniqueness_score = 100.0

        component_scores: dict[str, float] = {
            "relevance": float(relevance_score),
            "similarity_quality": float(sim_quality),
            "length_parity": float(length_parity),
            "structural_parity": float(structural_parity),
            "uniqueness": float(uniqueness_score),
        }

        if "duplicate" in option_flags:
            quality_score = 0.0
        else:
            quality_score = compute_weighted_distractor_score(component_scores)

        classification = classify_distractor(quality_score, option_flags)
        if classification == "weak":
            _add_overall_flag("weak_distractor")

        recommendation = _build_distractor_recommendation(
            option, classification, option_flags
        )

        distractor_results.append(
            {
                "option_index": int(idx),
                "option": str(option),
                "quality_score": float(quality_score),
                "classification": str(classification),
                "component_scores": component_scores,
                "flags": option_flags,
                "recommendation": recommendation,
                "raw_diagnostics": {
                    "format": str(option_formats[idx]),
                    "question_similarity": round(question_sim, 4),
                    "context_similarity": round(context_sim, 4)
                    if context_sim is not None
                    else None,
                    "raw_relevance": round(raw_relevance, 4),
                    "answer_similarity": round(answer_sim, 4),
                },
            }
        )

    overall_quality = (
        round(
            sum(d["quality_score"] for d in distractor_results)
            / len(distractor_results),
            2,
        )
        if distractor_results
        else 0.0
    )

    degraded_mode = not used_member2_encoder
    if degraded_mode:
        _add_overall_flag("tfidf_degraded_mode")

    return {
        "distractors": distractor_results,
        "distractor_quality": float(overall_quality),
        "used_member2_encoder": bool(used_member2_encoder),
        "degraded_mode": degraded_mode,
        "embedding_backend": "sentence_transformers" if used_member2_encoder else "tfidf_fallback",
        "needs_review": bool(
            degraded_mode
            or overall_flags
            or any(
                d["classification"] in ("duplicate", "potentially_ambiguous", "weak")
                for d in distractor_results
            )
        ),
        "flags": overall_flags,
    }
