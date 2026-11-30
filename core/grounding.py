"""Factual grounding and ambiguity detection module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

import re
from typing import Any

from core import retrieval as core_retrieval
from core.validation import validate_mcq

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


def verify_grounding(
    mcq: dict[str, Any],
    evidence: list[dict[str, Any]],
) -> dict[str, Any]:
    """Evaluate whether the MCQ's designated answer is factually supported.

    Args:
        mcq: Validated MCQ dictionary.
        evidence: Retrieved evidence passages from core.retrieval.

    Returns:
        Grounding assessment dictionary (status, scores, and flags).
    """
    question = str(mcq.get("question", ""))
    options = mcq.get("options", [])
    correct_index = int(mcq.get("correct_index", 0))
    correct_answer = str(options[correct_index]) if options else ""

    option_claims = mcq.get("option_claims")
    if isinstance(option_claims, list) and len(option_claims) == len(options):
        claim_text = str(option_claims[correct_index])
    else:
        claim_text = f"{question} {correct_answer}".strip()

    if not evidence:
        return {
            "grounding_status": "unsupported",
            "support_score": 0.0,
            "retrieval_score": 0.0,
            "best_evidence": None,
            "contradiction_detected": False,
            "flags": ["no_evidence_found"],
            "needs_review": True,
        }

    scored_passages = [
        (ev, _score_option_against_evidence(question, correct_answer, claim_text, ev))
        for ev in evidence
    ]

    best_ev, best_metrics = max(
        scored_passages, key=lambda item: item[1]["support_score"]
    )
    max_retrieval_score = max(
        max(0.0, min(1.0, float(ev.get("similarity", 0.0)))) for ev in evidence
    )
    any_contradiction = any(m["contradiction"] for _, m in scored_passages)
    non_contradicted_support = any(
        not m["contradiction"] and m["support_score"] >= 0.65
        for _, m in scored_passages
    )

    flags: list[str] = []
    if any_contradiction and not non_contradicted_support:
        grounding_status = "unsupported"
        flags.append("contradicted_by_evidence")
    elif (
        best_metrics["support_score"] >= 0.65
        and best_metrics["answer_overlap"] >= 0.5
        and max_retrieval_score >= 0.45
    ):
        grounding_status = "supported"
    elif best_metrics["support_score"] >= 0.35 or max_retrieval_score >= 0.40:
        grounding_status = "needs_review"
        if best_metrics["answer_overlap"] == 0.0:
            flags.append("answer_not_explicitly_stated")
        else:
            flags.append("weak_factual_support")
    else:
        grounding_status = "unsupported"
        flags.append("insufficient_evidence")

    return {
        "grounding_status": grounding_status,
        "support_score": round(best_metrics["support_score"], 4),
        "retrieval_score": round(max_retrieval_score, 4),
        "best_evidence": best_ev,
        "contradiction_detected": any_contradiction and not non_contradicted_support,
        "flags": flags,
        "needs_review": grounding_status != "supported",
    }


def detect_ambiguity(
    mcq: dict[str, Any],
    evidence: list[dict[str, Any]],
) -> dict[str, Any]:
    """Detect ambiguity or multiple potentially valid answers in an MCQ.

    Args:
        mcq: Validated MCQ dictionary.
        evidence: Retrieved evidence passages from core.retrieval.

    Returns:
        Ambiguity analysis dictionary with detected flags and details.
    """
    if not evidence:
        return {
            "is_ambiguous": False,
            "ambiguous_options": [],
            "correct_support_score": 0.0,
            "flags": [],
        }

    question = str(mcq.get("question", ""))
    options = mcq.get("options", [])
    correct_index = int(mcq.get("correct_index", 0))
    option_claims = mcq.get("option_claims")

    def _claim_for(idx: int, opt: str) -> str:
        if isinstance(option_claims, list) and len(option_claims) == len(options):
            return str(option_claims[idx])
        return f"{question} {opt}".strip()

    def _covered_stem_tokens(option_str: str) -> set[str]:
        opt_toks = _content_tokens(option_str) or set(_tokenize(option_str))
        stem_toks = _content_tokens(question)
        covered: set[str] = set()
        for ev in evidence:
            for sent in _split_sentences(str(ev.get("text", ""))):
                sent_toks = _content_tokens(sent) or set(_tokenize(sent))
                if opt_toks & sent_toks:
                    covered |= stem_toks & sent_toks
        return covered

    correct_answer = str(options[correct_index]) if options else ""
    correct_claim = _claim_for(correct_index, correct_answer)
    correct_covered = _covered_stem_tokens(correct_answer)
    correct_support = max(
        _score_option_against_evidence(question, correct_answer, correct_claim, ev)[
            "support_score"
        ]
        for ev in evidence
    )

    ambiguous_options: list[dict[str, Any]] = []
    for idx, option in enumerate(options):
        if idx == correct_index:
            continue
        opt_str = str(option)
        opt_claim = _claim_for(idx, opt_str)
        opt_scores = [
            _score_option_against_evidence(question, opt_str, opt_claim, ev)
            for ev in evidence
        ]
        best_opt = max(opt_scores, key=lambda m: m["support_score"])
        dist_support = best_opt["support_score"]
        dist_covered = _covered_stem_tokens(opt_str)

        # If the correct answer's sentences cover stem predicates that this
        # distractor's sentences never cover, it is not genuinely ambiguous.
        if correct_covered - dist_covered:
            continue

        if not best_opt["contradiction"] and (
            dist_support >= 0.55
            or (
                correct_support >= 0.35
                and dist_support >= 0.35
                and dist_support >= correct_support - 0.10
            )
        ):
            ambiguous_options.append(
                {
                    "index": idx,
                    "option": opt_str,
                    "support_score": round(dist_support, 4),
                }
            )

    flags = ["multiple_supported_options"] if ambiguous_options else []
    return {
        "is_ambiguous": len(ambiguous_options) > 0,
        "ambiguous_options": ambiguous_options,
        "correct_support_score": round(correct_support, 4),
        "flags": flags,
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
            "review_reasons": [
                "Document index is missing or invalid; retrieval could not be performed.",
                "Factual verification (NLI) is unavailable in retrieval-only mode.",
            ],
            "flags": ["missing_document_index", "retrieval_only_baseline"],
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
