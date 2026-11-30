"""Distractor plausibility and quality scoring module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

import re
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from core import embeddings as core_embeddings


def _normalize(text: str) -> str:
    """Normalize option text for duplicate and exact comparisons."""
    return " ".join(text.strip().lower().split())


def _tokenize_words(text: str) -> list[str]:
    """Extract lowercase alphanumeric word tokens."""
    return re.findall(r"[a-z0-9]+", text.lower())


def _compute_similarity_matrix(texts: list[str]) -> np.ndarray:
    """Compute pairwise cosine similarity using Member 2's encoder or TF-IDF fallback."""
    if not texts:
        return np.zeros((0, 0), dtype=float)

    try:
        vectors = np.asarray(core_embeddings.encode_text(texts), dtype=float)
        if vectors.ndim == 2 and vectors.shape[0] == len(texts):
            return np.clip(cosine_similarity(vectors), 0.0, 1.0)
    except NotImplementedError:
        pass

    # Fallback when Member 2's Sentence Transformer encoder is not yet implemented.
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
    tfidf_matrix = vectorizer.fit_transform(texts)
    return np.clip(cosine_similarity(tfidf_matrix), 0.0, 1.0)


def _parity_score(option: str, correct_answer: str) -> float:
    """Measure length and word-count parity between a distractor and the answer."""
    opt_words = max(1, len(_tokenize_words(option)))
    ans_words = max(1, len(_tokenize_words(correct_answer)))
    word_parity = min(opt_words, ans_words) / max(opt_words, ans_words)

    opt_chars = max(1, len(option.strip()))
    ans_chars = max(1, len(correct_answer.strip()))
    char_parity = min(opt_chars, ans_chars) / max(opt_chars, ans_chars)

    return 0.65 * word_parity + 0.35 * char_parity


def _plausibility_from_answer_sim(answer_sim: float) -> float:
    """Score distractor plausibility in a Goldilocks zone relative to the answer."""
    if answer_sim >= 0.92:
        return 0.25
    if answer_sim >= 0.30:
        return min(1.0, 0.65 + 0.35 * ((answer_sim - 0.30) / 0.62))
    return answer_sim / 0.30 * 0.65


def analyze_distractors(
    mcq: dict[str, Any],
    evidence: list[dict[str, Any]],
) -> dict[str, Any]:
    """Evaluate plausibility and quality of incorrect MCQ options (distractors).

    Args:
        mcq: Validated MCQ dictionary.
        evidence: Retrieved evidence passages from core.retrieval.

    Returns:
        Distractor analysis dictionary with 'distractors', 'distractor_quality',
        and 'flags'.
    """
    question = str(mcq.get("question", ""))
    options = [str(opt) for opt in mcq.get("options", [])]
    correct_index = int(mcq.get("correct_index", 0))

    if len(options) < 2 or not (0 <= correct_index < len(options)):
        return {
            "distractors": [],
            "distractor_quality": 0.0,
            "flags": ["insufficient_options"],
        }

    correct_answer = options[correct_index]
    evidence_text = " ".join(str(ev.get("text", "")) for ev in evidence).strip()
    context_text = f"{question} {evidence_text}".strip()

    # Build embedding matrix for [context_text, correct_answer, *options]
    texts_to_embed = [context_text, correct_answer, *options]
    sim_matrix = _compute_similarity_matrix(texts_to_embed)

    context_words = set(_tokenize_words(context_text))
    seen_normalized: dict[str, int] = {_normalize(correct_answer): correct_index}

    distractor_results: list[dict[str, Any]] = []
    flags: list[str] = []

    def _add_flag(flag: str) -> None:
        if flag not in flags:
            flags.append(flag)

    for idx, option in enumerate(options):
        if idx == correct_index:
            continue

        norm_opt = _normalize(option)
        is_duplicate = norm_opt in seen_normalized
        seen_normalized.setdefault(norm_opt, idx)

        opt_embed_row = 2 + idx
        context_sim = float(sim_matrix[opt_embed_row, 0])
        answer_sim = float(sim_matrix[opt_embed_row, 1])

        opt_words = set(_tokenize_words(option))
        lexical_context_hit = (
            len(opt_words & context_words) / len(opt_words) if opt_words else 0.0
        )
        relevance_score = min(1.0, max(context_sim, 0.70 * context_sim + 0.30 * lexical_context_hit))
        parity = _parity_score(option, correct_answer)
        plausibility = _plausibility_from_answer_sim(answer_sim)

        option_flags: list[str] = []
        if is_duplicate:
            quality_score = 0.0
            label = "duplicate"
            option_flags.append("duplicate_option")
            _add_flag("duplicate_options")
        else:
            raw_score = 100.0 * (
                0.45 * relevance_score + 0.35 * plausibility + 0.20 * parity
            )
            quality_score = round(max(0.0, min(100.0, raw_score)), 2)

            if answer_sim >= 0.92:
                option_flags.append("too_similar_to_answer")
                _add_flag("ambiguous_distractor")
            if parity < 0.35:
                option_flags.append("length_parity_mismatch")
                _add_flag("option_parity_mismatch")
            if relevance_score < 0.25 and answer_sim < 0.25:
                option_flags.append("off_topic_distractor")
                _add_flag("weak_distractor")
            elif quality_score < 40.0:
                option_flags.append("weak_distractor")
                _add_flag("weak_distractor")

            if quality_score >= 65.0:
                label = "strong"
            elif quality_score >= 40.0:
                label = "moderate"
            else:
                label = "weak"

        distractor_results.append(
            {
                "index": idx,
                "option": option,
                "relevance_score": round(relevance_score, 4),
                "answer_similarity": round(answer_sim, 4),
                "parity_score": round(parity, 4),
                "quality_score": quality_score,
                "label": label,
                "flags": option_flags,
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

    return {
        "distractors": distractor_results,
        "distractor_quality": max(0.0, min(100.0, overall_quality)),
        "flags": flags,
    }
