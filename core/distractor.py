"""Distractor plausibility and quality scoring module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from core import embeddings as core_embeddings
from core.validation import normalize_option, validate_mcq

RELEVANCE_UNRELATED_THRESHOLD = 0.25
ANSWER_EQUIVALENCE_THRESHOLD = 0.92
TARGET_ANSWER_SIMILARITY = 0.65


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    """Clamp a floating-point value to [low, high]."""
    return max(low, min(high, value))


def _encode_batch(texts: list[str]) -> tuple[np.ndarray, bool]:
    """Batch-encode texts via Member 2's encode_text, with TF-IDF fallback if stubbed."""
    try:
        vectors = np.asarray(core_embeddings.encode_text(texts), dtype=float)
        if vectors.ndim == 2 and vectors.shape[0] == len(texts):
            return vectors, True
    except NotImplementedError:
        pass

    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
    vectors = vectorizer.fit_transform(texts).toarray()
    return vectors, False


def _similarity_quality(answer_similarity: float) -> float:
    """Compute moderate answer-relatedness quality around target 0.65 (0-100)."""
    raw = 1.0 - abs(answer_similarity - TARGET_ANSWER_SIMILARITY) / TARGET_ANSWER_SIMILARITY
    return round(100.0 * _clamp(raw, 0.0, 1.0), 2)


def analyze_distractors(
    mcq: dict[str, Any],
    evidence: list[dict[str, Any]],
) -> dict[str, Any]:
    """Evaluate semantic relevance and answer-relatedness of MCQ distractors.

    Batch-encodes the question, marked correct answer, all four options, and
    retrieved source context (when available) using Member 2's
    ``core.embeddings.encode_text`` function.

    Args:
        mcq: Validated MCQ dictionary.
        evidence: Retrieved evidence passages from core.retrieval.

    Returns:
        Dictionary with per-distractor semantic component scores, raw cosine
        similarities, option indices, warning flags, and heuristic metadata.
    """
    validate_mcq(mcq)

    question = str(mcq["question"])
    options: list[str] = mcq["options"]
    correct_index: int = mcq["correct_index"]
    correct_answer = options[correct_index]

    source_context = " ".join(
        str(ev.get("text", "")).strip() for ev in evidence if str(ev.get("text", "")).strip()
    ).strip()

    # Batch-encode: [question, correct_answer, opt_0..opt_3, (optional source_context)]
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

    question_idx = 0
    answer_idx = 1
    context_idx = 6 if has_context else None

    distractor_results: list[dict[str, Any]] = []
    flags: list[str] = []

    def _add_flag(flag: str) -> None:
        if flag not in flags:
            flags.append(flag)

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

        option_flags: list[str] = []
        if raw_relevance < RELEVANCE_UNRELATED_THRESHOLD:
            option_flags.append("potentially_unrelated")
            _add_flag("weak_distractor")
        if answer_sim > ANSWER_EQUIVALENCE_THRESHOLD:
            option_flags.append("potentially_equivalent")
            _add_flag("ambiguous_distractor")

        distractor_results.append(
            {
                "index": idx,
                "option": option,
                "question_similarity": round(question_sim, 4),
                "context_similarity": round(context_sim, 4) if context_sim is not None else None,
                "raw_relevance": round(raw_relevance, 4),
                "answer_similarity": round(answer_sim, 4),
                "relevance_score": relevance_score,
                "similarity_quality": sim_quality,
                "flags": option_flags,
            }
        )

    # Simple mean of semantic component scores (weighted scoring deferred).
    mean_component = (
        round(
            sum(
                0.5 * (d["relevance_score"] + d["similarity_quality"])
                for d in distractor_results
            )
            / len(distractor_results),
            2,
        )
        if distractor_results
        else 0.0
    )

    return {
        "distractors": distractor_results,
        "distractor_quality": mean_component,
        "used_member2_encoder": used_member2_encoder,
        "flags": flags,
    }
