"""MCQ structural and input validation module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from itertools import combinations
from typing import Any
import unicodedata

EXPECTED_OPTION_COUNT = 4
MAX_QUESTION_ID_LENGTH = 100
MAX_QUESTION_LENGTH = 2000
MAX_OPTION_LENGTH = 500
MAX_CLAIM_LENGTH = 1000


def normalize_option(text: str) -> str:
    """Normalize option text with Unicode NFKC and collapsed whitespace.

    Case is intentionally preserved so case-sensitive programming tokens
    (e.g., ``True`` vs ``true``) remain distinguishable.
    """
    nfkc = unicodedata.normalize("NFKC", text)
    return " ".join(nfkc.split())


def validate_mcq(mcq: dict[str, Any]) -> None:
    """Validate an MCQ dictionary against the Shared MCQ Data Contract.

    Args:
        mcq: Input MCQ dictionary containing ``question_id``, ``question``,
            ``options`` (exactly four strings), ``correct_index`` (0..3),
            and optional ``option_claims`` (four aligned strings; empty means
            unknown).

    Returns:
        None when the MCQ is structurally valid.

    Raises:
        ValueError: If the MCQ is not a dict or violates any contract rule.
    """
    if not isinstance(mcq, dict):
        raise ValueError("MCQ input must be a dictionary.")

    required_fields = ("question_id", "question", "options", "correct_index")
    missing = [field for field in required_fields if field not in mcq]
    if missing:
        raise ValueError(f"Missing required MCQ field(s): {', '.join(missing)}.")

    question_id = mcq["question_id"]
    if not isinstance(question_id, str) or not question_id.strip():
        raise ValueError("'question_id' must be a non-empty string.")
    if len(question_id.strip()) > MAX_QUESTION_ID_LENGTH:
        raise ValueError(
            f"'question_id' exceeds maximum length of {MAX_QUESTION_ID_LENGTH} characters."
        )

    question = mcq["question"]
    if not isinstance(question, str) or not question.strip():
        raise ValueError("'question' must be a non-empty string.")
    if len(question.strip()) > MAX_QUESTION_LENGTH:
        raise ValueError(
            f"'question' exceeds maximum length of {MAX_QUESTION_LENGTH} characters."
        )

    options = mcq["options"]
    if not isinstance(options, list):
        raise ValueError("'options' must be a list of exactly 4 strings.")
    if len(options) != EXPECTED_OPTION_COUNT:
        raise ValueError(
            f"'options' must contain exactly {EXPECTED_OPTION_COUNT} items, got {len(options)}."
        )

    for idx, option in enumerate(options):
        if not isinstance(option, str) or not option.strip():
            raise ValueError(f"Option at index {idx} must be a non-empty string.")
        if len(option.strip()) > MAX_OPTION_LENGTH:
            raise ValueError(
                f"Option at index {idx} exceeds maximum length of {MAX_OPTION_LENGTH} characters."
            )

    correct_index = mcq["correct_index"]
    if isinstance(correct_index, bool) or not isinstance(correct_index, int):
        raise ValueError("'correct_index' must be an integer from 0 to 3 (booleans are not allowed).")
    if not (0 <= correct_index < EXPECTED_OPTION_COUNT):
        raise ValueError(
            f"'correct_index' must be between 0 and {EXPECTED_OPTION_COUNT - 1}, got {correct_index}."
        )

    if "option_claims" in mcq and mcq["option_claims"] is not None:
        option_claims = mcq["option_claims"]
        if not isinstance(option_claims, list):
            raise ValueError("'option_claims' must be a list of 4 strings when provided.")
        if len(option_claims) != EXPECTED_OPTION_COUNT:
            raise ValueError(
                f"'option_claims' must contain exactly {EXPECTED_OPTION_COUNT} items aligned with 'options', got {len(option_claims)}."
            )
        for idx, claim in enumerate(option_claims):
            if not isinstance(claim, str):
                raise ValueError(
                    f"Option claim at index {idx} must be a string (use '' for unknown)."
                )
            if len(claim.strip()) > MAX_CLAIM_LENGTH:
                raise ValueError(
                    f"Option claim at index {idx} exceeds maximum length of {MAX_CLAIM_LENGTH} characters."
                )


def detect_duplicate_options(mcq: dict[str, Any]) -> list[dict[str, Any]]:
    """Detect exact and case-only duplicate options across all six pairs.

    Preserves original option indices and text, and returns quality warnings
    rather than rejecting otherwise valid MCQs.
    """
    validate_mcq(mcq)
    options: list[str] = mcq["options"]
    correct_index: int = mcq["correct_index"]
    normalized = [normalize_option(opt) for opt in options]

    warnings: list[dict[str, Any]] = []
    for i, j in combinations(range(EXPECTED_OPTION_COUNT), 2):
        norm_i = normalized[i]
        norm_j = normalized[j]
        involves_correct = i == correct_index or j == correct_index

        if norm_i == norm_j:
            warnings.append(
                {
                    "flag": "duplicate_option",
                    "indices": (i, j),
                    "options": (options[i], options[j]),
                    "normalized": norm_i,
                    "involves_correct": involves_correct,
                    "message": (
                        f"Options at indices {i} and {j} are duplicates after "
                        f"NFKC/whitespace normalization: {options[i]!r} vs {options[j]!r}."
                    ),
                }
            )
        elif norm_i.casefold() == norm_j.casefold():
            warnings.append(
                {
                    "flag": "case_only_duplicate",
                    "indices": (i, j),
                    "options": (options[i], options[j]),
                    "normalized": norm_i.casefold(),
                    "involves_correct": involves_correct,
                    "message": (
                        f"Options at indices {i} and {j} differ only by letter case "
                        f"({options[i]!r} vs {options[j]!r}); verify if case sensitivity is intentional."
                    ),
                }
            )

    return warnings
