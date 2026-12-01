"""Factual grounding and ambiguity detection module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from functools import lru_cache
import re
from typing import Any

import numpy as np

from core import retrieval as core_retrieval
from core.validation import validate_mcq

NLI_MODEL_NAME = "cross-encoder/nli-deberta-v3-small"
NLI_ENTAILMENT_THRESHOLD = 0.80
NLI_CONTRADICTION_THRESHOLD = 0.80

_COMPLEX_QUESTION_RE = re.compile(
    r"(?:\b(?:not|except|false|incorrect|never|output|prints|returns|evaluates)\b|>>>|```)",
    re.IGNORECASE,
)

_STOPWORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
        "has", "have", "in", "is", "it", "its", "of", "on", "or", "that",
        "the", "this", "to", "was", "were", "which", "who", "what", "when",
        "where", "why", "how", "with", "primarily", "used", "following",
    }
)

_NEGATION_TOKENS = frozenset(
    {
        "not", "never", "no", "none", "neither", "nor", "cannot", "cant",
        "isnt", "arent", "wasnt", "werent", "doesnt", "dont", "didnt",
        "false", "incorrect", "invalid",
    }
)

_ANTONYM_PAIRS: tuple[tuple[str, str], ...] = (
    ("mutable", "immutable"),
    ("true", "false"),
    ("encrypted", "unencrypted"),
    ("increase", "decrease"),
    ("increases", "decreases"),
    ("allow", "prevent"),
    ("allows", "prevents"),
    ("valid", "invalid"),
    ("possible", "impossible"),
    ("public", "private"),
    ("static", "dynamic"),
)


def _tokenize(text: str) -> list[str]:
    """Extract lowercase alphanumeric tokens with acronym-safe plural normalization."""
    raw_tokens = re.findall(r"[A-Za-z0-9]+", text)
    normalized: list[str] = []
    for raw in raw_tokens:
        lower = raw.lower()
        is_acronym = raw.isupper() and len(raw) >= 2
        if not is_acronym and len(lower) > 3:
            if lower.endswith("ies") and len(lower) > 4:
                lower = lower[:-3] + "y"
            elif lower.endswith("s") and not lower.endswith(("ss", "us", "is")):
                lower = lower[:-1]
        normalized.append(lower)
    return normalized


def _content_tokens(text: str) -> set[str]:
    """Return meaningful non-stopword tokens for overlap scoring."""
    return {tok for tok in _tokenize(text) if tok not in _STOPWORDS}


def _extract_numbers(text: str) -> set[str]:
    """Extract numeric literals (integers/decimals) from text."""
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def _split_sentences(text: str) -> list[str]:
    """Split passage text into simple sentence-like segments."""
    parts = re.split(r"[.!?\n;]+", text)
    return [part.strip() for part in parts if part.strip()]


def _has_polarity_mismatch(claim_text: str, evidence_sentence: str) -> bool:
    """Detect negation or direct antonym contradiction between claim and evidence."""
    claim_tokens = set(_tokenize(claim_text))
    ev_tokens = set(_tokenize(evidence_sentence))

    claim_neg = bool(claim_tokens & _NEGATION_TOKENS)
    ev_neg = bool(ev_tokens & _NEGATION_TOKENS)
    if claim_neg != ev_neg:
        return True

    for word_a, word_b in _ANTONYM_PAIRS:
        if (word_a in claim_tokens and word_b in ev_tokens) or (
            word_b in claim_tokens and word_a in ev_tokens
        ):
            return True

    return False


def _score_option_against_evidence(
    question: str,
    option: str,
    claim_text: str,
    evidence_item: dict[str, Any],
) -> dict[str, Any]:
    """Score how strongly a single evidence passage supports an option."""
    ev_text = str(evidence_item.get("text", ""))
    retrieval_sim = max(0.0, min(1.0, float(evidence_item.get("similarity", 0.0))))

    option_norm = " ".join(option.strip().lower().split())
    ev_norm = " ".join(ev_text.strip().lower().split())

    option_tokens = _content_tokens(option) or set(_tokenize(option))
    ev_tokens = _content_tokens(ev_text) or set(_tokenize(ev_text))
    stem_tokens = _content_tokens(question)

    if option_norm and re.search(rf"\b{re.escape(option_norm)}\b", ev_norm):
        answer_overlap = 1.0
    elif option_tokens:
        answer_overlap = len(option_tokens & ev_tokens) / len(option_tokens)
    else:
        answer_overlap = 0.0

    if stem_tokens:
        sentences = _split_sentences(ev_text)
        matching_sentences = [
            s for s in sentences if option_tokens & (_content_tokens(s) or set(_tokenize(s)))
        ]
        if matching_sentences:
            stem_overlap = max(
                len(stem_tokens & (_content_tokens(s) or set(_tokenize(s))))
                / len(stem_tokens)
                for s in matching_sentences
            )
        else:
            stem_overlap = len(stem_tokens & ev_tokens) / len(stem_tokens)
    else:
        stem_overlap = 0.0

    # Check numeric consistency when the option or claim specifies numbers.
    answer_nums = _extract_numbers(option)
    ev_nums = _extract_numbers(ev_text)
    numeric_mismatch = bool(answer_nums and ev_nums and not (answer_nums & ev_nums))

    # Check sentence-level polarity/negation mismatch where the option or claim appears.
    claim_tokens = _content_tokens(claim_text)
    contradiction = numeric_mismatch
    for sentence in _split_sentences(ev_text):
        sent_tokens = _content_tokens(sentence) or set(_tokenize(sentence))
        option_hit = answer_overlap >= 0.5 and bool(option_tokens & sent_tokens)
        claim_hit = bool(claim_tokens) and (
            len(claim_tokens & sent_tokens) / len(claim_tokens) >= 0.4
        )
        if (option_hit or claim_hit) and _has_polarity_mismatch(claim_text, sentence):
            contradiction = True
            break

    if contradiction:
        support_score = min(0.25, 0.35 * retrieval_sim)
    elif answer_overlap == 0.0:
        # High stem similarity without the answer present cannot prove support.
        support_score = min(0.39, 0.25 * retrieval_sim + 0.15 * stem_overlap)
    else:
        support_score = (
            0.40 * retrieval_sim + 0.40 * answer_overlap + 0.20 * stem_overlap
        )

    return {
        "support_score": max(0.0, min(1.0, support_score)),
        "retrieval_sim": retrieval_sim,
        "answer_overlap": answer_overlap,
        "stem_overlap": stem_overlap,
        "contradiction": contradiction,
    }


@lru_cache(maxsize=1)
def get_nli_model() -> Any:
    """Load and cache the CPU CrossEncoder NLI model lazily."""
    from sentence_transformers import CrossEncoder

    return CrossEncoder(NLI_MODEL_NAME, device="cpu")


def _extract_nli_label_indices(model: Any) -> dict[str, int]:
    """Inspect model.config.id2label dynamically without assuming class order."""
    inner_model = getattr(model, "model", model)
    config = getattr(inner_model, "config", None)
    id2label = getattr(config, "id2label", None)
    if not isinstance(id2label, dict) or not id2label:
        raise ValueError("NLI model is missing a valid config.id2label mapping.")

    label_to_idx: dict[str, int] = {}
    for idx, label in id2label.items():
        label_to_idx[str(label).strip().lower()] = int(idx)

    required = ("entailment", "contradiction", "neutral")
    missing = [name for name in required if name not in label_to_idx]
    if missing:
        raise ValueError(
            f"NLI model id2label is missing required classes: {', '.join(missing)}."
        )
    return label_to_idx


def _to_probabilities(raw_scores: Any) -> np.ndarray:
    """Convert raw NLI logits to probabilities via softmax; avoid double-normalizing."""
    arr = np.asarray(raw_scores, dtype=float)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.ndim != 2 or arr.shape[1] < 3:
        raise ValueError(f"Unexpected NLI prediction shape: {arr.shape}.")

    # Apply softmax only when scores look like unnormalized logits.
    row_sums = arr.sum(axis=1)
    already_probs = (
        np.all(arr >= 0.0)
        and np.all(arr <= 1.0)
        and np.all(np.abs(row_sums - 1.0) <= 1e-3)
    )
    if already_probs:
        return arr

    shifted = arr - np.max(arr, axis=1, keepdims=True)
    exp_scores = np.exp(shifted)
    return exp_scores / np.sum(exp_scores, axis=1, keepdims=True)


def _is_complex_reasoning_question(question: str, claim: str) -> bool:
    """Detect negative, code-output, or numeric-reasoning patterns needing caution."""
    combined = f"{question} {claim}"
    if _COMPLEX_QUESTION_RE.search(combined):
        return True
    return bool(re.search(r"\b\d+(?:\.\d+)?\b", claim))


def _evaluate_claim_with_nli(
    question: str,
    claim: str,
    evidence: list[dict[str, Any]],
    *,
    entailment_threshold: float = NLI_ENTAILMENT_THRESHOLD,
    contradiction_threshold: float = NLI_CONTRADICTION_THRESHOLD,
) -> dict[str, Any]:
    """Evaluate a single declarative claim against evidence using cached NLI."""
    similarities = [
        float(ev["similarity"])
        for ev in evidence
        if isinstance(ev, dict) and ev.get("similarity") is not None
    ]
    max_retrieval_score = round(max(similarities), 4) if similarities else None

    if not evidence:
        return {
            "grounding_status": "insufficient_evidence",
            "retrieval_score": None,
            "evidence_predictions": [],
            "best_evidence": None,
            "entailment_score": 0.0,
            "contradiction_score": 0.0,
            "flags": ["no_evidence_found"],
            "review_reasons": ["No source evidence passages were provided for NLI verification."],
            "needs_review": True,
        }

    if not claim.strip():
        return {
            "grounding_status": "needs_review",
            "retrieval_score": max_retrieval_score,
            "evidence_predictions": [],
            "best_evidence": evidence[0],
            "entailment_score": 0.0,
            "contradiction_score": 0.0,
            "flags": ["missing_option_claim", "retrieval_only_baseline"],
            "review_reasons": [
                "Declarative 'option_claims' entry is missing; "
                "falling back to retrieval-only review without concatenating question and answer."
            ],
            "needs_review": True,
        }

    hypothesis = claim.strip()
    valid_evidence = [
        ev for ev in evidence if isinstance(ev, dict) and str(ev.get("text", "")).strip()
    ]
    if not valid_evidence:
        return {
            "grounding_status": "insufficient_evidence",
            "retrieval_score": max_retrieval_score,
            "evidence_predictions": [],
            "best_evidence": None,
            "entailment_score": 0.0,
            "contradiction_score": 0.0,
            "flags": ["no_evidence_found"],
            "review_reasons": ["Retrieved evidence passages contain no text."],
            "needs_review": True,
        }

    try:
        model = get_nli_model()
        label_map = _extract_nli_label_indices(model)
        pairs = [(str(ev["text"]), hypothesis) for ev in valid_evidence]
        raw_preds = model.predict(pairs)
        probs = _to_probabilities(raw_preds)
    except Exception as exc:
        return {
            "grounding_status": "needs_review",
            "retrieval_score": max_retrieval_score,
            "evidence_predictions": [],
            "best_evidence": valid_evidence[0],
            "entailment_score": 0.0,
            "contradiction_score": 0.0,
            "flags": ["nli_unavailable", "retrieval_only_baseline"],
            "review_reasons": [
                f"NLI verification failed or is unavailable ({exc}); "
                "preserving retrieval-only review status."
            ],
            "needs_review": True,
        }

    ent_idx = label_map["entailment"]
    con_idx = label_map["contradiction"]
    neu_idx = label_map["neutral"]

    evidence_predictions: list[dict[str, Any]] = []
    for ev, row in zip(valid_evidence, probs):
        ent_score = float(row[ent_idx])
        con_score = float(row[con_idx])
        neu_score = float(row[neu_idx])

        pred_entry = _preserve_evidence_item(ev)
        pred_entry.update(
            {
                "hypothesis": hypothesis,
                "entailment": round(ent_score, 4),
                "contradiction": round(con_score, 4),
                "neutral": round(neu_score, 4),
                "predicted_label": max(
                    ("entailment", "contradiction", "neutral"),
                    key=lambda lbl: {
                        "entailment": ent_score,
                        "contradiction": con_score,
                        "neutral": neu_score,
                    }[lbl],
                ),
            }
        )
        evidence_predictions.append(pred_entry)

    max_entailment = max(p["entailment"] for p in evidence_predictions)
    max_contradiction = max(p["contradiction"] for p in evidence_predictions)
    strong_entailment = max_entailment >= entailment_threshold
    strong_contradiction = max_contradiction >= contradiction_threshold

    best_ev = max(evidence_predictions, key=lambda p: p["entailment"])
    flags: list[str] = []
    review_reasons: list[str] = []

    if strong_entailment and strong_contradiction:
        grounding_status = "needs_review"
        flags.append("conflicting_evidence")
        review_reasons.append(
            "Retrieved passages show both strong entailment and strong contradiction; human review required."
        )
        needs_review = True
    elif strong_contradiction:
        grounding_status = "contradicted"
        flags.append("contradicted_by_evidence")
        review_reasons.append(
            "Option claim is strongly contradicted by retrieved source evidence."
        )
        needs_review = True
    elif strong_entailment:
        grounding_status = "supported"
        if _is_complex_reasoning_question(question, hypothesis):
            flags.append("complex_reasoning_caution")
            review_reasons.append(
                "Question or claim involves negation, numeric values, or code-output reasoning; "
                "human review is recommended."
            )
            needs_review = True
        else:
            needs_review = False
    else:
        grounding_status = "insufficient_evidence"
        flags.append("insufficient_evidence")
        review_reasons.append(
            "Retrieved passages are neutral or below the NLI support threshold."
        )
        needs_review = True

    return {
        "grounding_status": grounding_status,
        "retrieval_score": max_retrieval_score,
        "evidence_predictions": evidence_predictions,
        "best_evidence": best_ev,
        "entailment_score": round(max_entailment, 4),
        "contradiction_score": round(max_contradiction, 4),
        "flags": flags,
        "review_reasons": review_reasons,
        "needs_review": needs_review,
    }


def verify_grounding(
    mcq: dict[str, Any],
    evidence: list[dict[str, Any]],
    *,
    entailment_threshold: float = NLI_ENTAILMENT_THRESHOLD,
    contradiction_threshold: float = NLI_CONTRADICTION_THRESHOLD,
) -> dict[str, Any]:
    """Evaluate factual support of the marked answer using CrossEncoder NLI."""
    question = str(mcq.get("question", ""))
    options = mcq.get("options", [])
    correct_index = int(mcq.get("correct_index", 0))
    option_claims = mcq.get("option_claims")

    claim = ""
    if (
        isinstance(option_claims, list)
        and len(option_claims) == len(options)
        and isinstance(option_claims[correct_index], str)
    ):
        claim = option_claims[correct_index]

    return _evaluate_claim_with_nli(
        question,
        claim,
        evidence,
        entailment_threshold=entailment_threshold,
        contradiction_threshold=contradiction_threshold,
    )


def detect_ambiguity(
    mcq: dict[str, Any],
    evidence: list[dict[str, Any]],
    *,
    document_index: dict[str, Any] | None = None,
    marked_grounding: dict[str, Any] | None = None,
    entailment_threshold: float = NLI_ENTAILMENT_THRESHOLD,
    contradiction_threshold: float = NLI_CONTRADICTION_THRESHOLD,
    top_k: int = 3,
) -> dict[str, Any]:
    """Detect potentially supported distractors and multiple correct answers.

    Iterates over all four options while preserving original indices,
    optionally retrieving independent per-option evidence when ``document_index``
    is provided, and reusing ``marked_grounding`` for the designated answer.
    """
    validate_mcq(mcq)
    question = str(mcq["question"])
    options: list[str] = mcq["options"]
    correct_index: int = int(mcq["correct_index"])
    option_claims = mcq.get("option_claims")

    per_option_results: list[dict[str, Any]] = []
    partially_evaluated = False
    review_reasons: list[str] = []

    for idx, option in enumerate(options):
        if idx == correct_index and marked_grounding is not None:
            opt_eval = marked_grounding
            opt_evidence = list(evidence)
        else:
            opt_evidence = list(evidence)
            if isinstance(document_index, dict):
                query = f"{question} {option}".strip()
                try:
                    retrieved = core_retrieval.retrieve_evidence(
                        query, document_index, top_k=top_k
                    )
                    if retrieved is not None:
                        opt_evidence = [
                            _preserve_evidence_item(ev)
                            for ev in retrieved
                            if isinstance(ev, dict)
                        ]
                except NotImplementedError:
                    pass
                except Exception as exc:
                    partially_evaluated = True
                    review_reasons.append(
                        f"Per-option retrieval failed for option index {idx} ({exc})."
                    )

            claim = ""
            if (
                isinstance(option_claims, list)
                and len(option_claims) == len(options)
                and isinstance(option_claims[idx], str)
            ):
                claim = option_claims[idx]

            opt_eval = _evaluate_claim_with_nli(
                question,
                claim,
                opt_evidence,
                entailment_threshold=entailment_threshold,
                contradiction_threshold=contradiction_threshold,
            )

        if opt_eval["grounding_status"] == "needs_review" or (
            "missing_option_claim" in opt_eval.get("flags", [])
            or "nli_unavailable" in opt_eval.get("flags", [])
        ):
            partially_evaluated = True

        per_option_results.append(
            {
                "option_index": int(idx),
                "option": str(option),
                "is_marked_correct": idx == correct_index,
                "grounding_status": str(opt_eval["grounding_status"]),
                "retrieval_score": opt_eval.get("retrieval_score"),
                "entailment_score": float(opt_eval.get("entailment_score", 0.0)),
                "contradiction_score": float(opt_eval.get("contradiction_score", 0.0)),
                "evidence": opt_evidence,
                "evidence_predictions": opt_eval.get("evidence_predictions", []),
                "review_reasons": list(opt_eval.get("review_reasons", [])),
                "flags": list(opt_eval.get("flags", [])),
            }
        )

    supported_indices = [
        r["option_index"]
        for r in per_option_results
        if r["grounding_status"] == "supported"
    ]
    supported_distractors = [
        r
        for r in per_option_results
        if not r["is_marked_correct"] and r["grounding_status"] == "supported"
    ]

    flags: list[str] = []
    if supported_distractors:
        flags.append("supported_distractor")
        idx_list = ", ".join(str(r["option_index"]) for r in supported_distractors)
        review_reasons.append(
            f"Non-marked option(s) at index {idx_list} are factually supported by source evidence."
        )
    if len(supported_indices) >= 2:
        flags.append("multiple_supported_options")
    if partially_evaluated:
        flags.append("ambiguity_not_fully_evaluated")
        review_reasons.append(
            "Ambiguity could not be fully evaluated for all options due to missing claims or uncertain NLI/retrieval."
        )

    return {
        "is_ambiguous": bool(supported_distractors),
        "multiple_correct_answers": len(supported_indices) >= 2,
        "supported_option_indices": supported_indices,
        "ambiguous_options": [
            {
                "option_index": r["option_index"],
                "option": r["option"],
                "entailment_score": r["entailment_score"],
            }
            for r in supported_distractors
        ],
        "per_option_results": per_option_results,
        "partially_evaluated": partially_evaluated,
        "flags": flags,
        "review_reasons": review_reasons,
    }


def _preserve_evidence_item(item: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of an evidence dict preserving all source metadata."""
    preserved = dict(item)
    if "similarity" in preserved and preserved["similarity"] is not None:
        preserved["similarity"] = float(preserved["similarity"])
    return preserved


def baseline_grounding(
    mcq: dict[str, Any],
    document_index: dict[str, Any] | None,
    *,
    top_k: int = 3,
) -> dict[str, Any]:
    """Run retrieval-only factual grounding baseline without NLI verification.

    Combines the question stem and marked answer into a semantic retrieval
    query, fetches the top-k passages via ``core.retrieval.retrieve_evidence``,
    and always flags the result for human review because retrieval similarity
    measures topical relatedness rather than factual support.

    Args:
        mcq: Validated MCQ dictionary.
        document_index: Document index built by ``build_document_index()``, or None.
        top_k: Maximum number of passages to retrieve (default 3).

    Returns:
        Grounding baseline dictionary with ``grounding_status="needs_review"``,
        ``needs_review=True``, ``retrieval_score``, preserved ``evidence``,
        ``review_reasons``, and ``flags``.
    """
    validate_mcq(mcq)

    question = str(mcq["question"]).strip()
    marked_answer = str(mcq["options"][mcq["correct_index"]]).strip()
    query = f"{question} {marked_answer}".strip()

    if document_index is None or not isinstance(document_index, dict):
        return {
            "grounding_status": "needs_review",
            "needs_review": True,
            "retrieval_score": None,
            "evidence": [],
            "query": query,
            "marked_answer": marked_answer,
            "is_mock": False,
            "review_reasons": [
                "Document index is missing or invalid; retrieval could not be performed.",
                "Factual verification (NLI) is unavailable in retrieval-only mode.",
            ],
            "flags": ["missing_document_index", "retrieval_only_baseline"],
        }

    if bool(document_index.get("is_mock")) or document_index.get("embeddings") is None:
        return {
            "grounding_status": "needs_review",
            "needs_review": True,
            "retrieval_score": None,
            "evidence": [],
            "query": query,
            "marked_answer": marked_answer,
            "is_mock": bool(document_index.get("is_mock", True)),
            "review_reasons": [
                "Preview or unindexed document index detected (is_mock=True or embeddings=None); "
                "reprocess the source document with the live engine before verification.",
            ],
            "flags": ["preview_document_index", "retrieval_only_baseline"],
        }

    try:
        raw_evidence = core_retrieval.retrieve_evidence(
            query,
            document_index,
            top_k=top_k,
        )
    except NotImplementedError as exc:
        return {
            "grounding_status": "needs_review",
            "needs_review": True,
            "retrieval_score": None,
            "evidence": [],
            "query": query,
            "marked_answer": marked_answer,
            "review_reasons": [
                f"Evidence retrieval is not yet implemented ({exc}).",
                "Factual verification (NLI) is unavailable in retrieval-only mode.",
            ],
            "flags": ["retrieval_unavailable", "retrieval_only_baseline"],
        }
    except Exception as exc:
        return {
            "grounding_status": "needs_review",
            "needs_review": True,
            "retrieval_score": None,
            "evidence": [],
            "query": query,
            "marked_answer": marked_answer,
            "review_reasons": [
                f"Evidence retrieval failed: {exc}",
                "Factual verification (NLI) is unavailable in retrieval-only mode.",
            ],
            "flags": ["retrieval_failed", "retrieval_only_baseline"],
        }

    evidence = [
        _preserve_evidence_item(ev)
        for ev in (raw_evidence or [])
        if isinstance(ev, dict)
    ]

    if not evidence:
        return {
            "grounding_status": "needs_review",
            "needs_review": True,
            "retrieval_score": None,
            "evidence": [],
            "query": query,
            "marked_answer": marked_answer,
            "review_reasons": [
                "No relevant source passages were retrieved for this question and marked answer.",
                "Factual verification (NLI) is unavailable in retrieval-only mode.",
            ],
            "flags": ["no_evidence_found", "retrieval_only_baseline"],
        }

    similarities = [
        float(ev["similarity"])
        for ev in evidence
        if ev.get("similarity") is not None
    ]
    retrieval_score = max(similarities) if similarities else None

    return {
        "grounding_status": "needs_review",
        "needs_review": True,
        "retrieval_score": retrieval_score,
        "evidence": evidence,
        "query": query,
        "marked_answer": marked_answer,
        "review_reasons": [
            "Retrieval-only mode: cosine similarity indicates topical relevance, not factual entailment or contradiction.",
            "Human review is required until NLI factual verification is enabled.",
        ],
        "flags": ["retrieval_only_baseline"],
    }
