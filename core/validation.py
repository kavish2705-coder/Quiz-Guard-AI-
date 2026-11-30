"""MCQ structural and input validation module for QuizGuard AI.

Owner: Member 3 (AI Verification Engineer)
Branch: feature/verification-engine
"""

from typing import Any


def _add_flag(flags: list[str], flag: str) -> None:
    """Append a diagnostic flag once while preserving order."""
    if flag not in flags:
        flags.append(flag)


def _normalize_option(text: str) -> str:
    """Normalize option text for case-insensitive duplicate comparison."""
    return " ".join(text.strip().lower().split())


def validate_mcq(mcq: dict[str, Any]) -> dict[str, Any]:
    """Validate an MCQ dictionary against the Shared MCQ Data Contract.

    Args:
        mcq: Input MCQ dictionary containing question_id, question, options,
            and zero-based correct_index.

    Returns:
        Validation report dictionary with keys 'is_valid', 'errors',
        'warnings', and 'flags'.
    """
    errors: list[str] = []
    warnings: list[str] = []
    flags: list[str] = []

    if not isinstance(mcq, dict):
        errors.append("MCQ input must be a dictionary.")
        _add_flag(flags, "invalid_mcq_schema")
        return {
            "is_valid": False,
            "errors": errors,
            "warnings": warnings,
            "flags": flags,
        }

    question_id = mcq.get("question_id")
    if not isinstance(question_id, str) or not question_id.strip():
        errors.append("'question_id' must be a non-empty string.")
        _add_flag(flags, "missing_question_id")

    question = mcq.get("question")
    if not isinstance(question, str) or not question.strip():
        errors.append("'question' must be a non-empty string.")
        _add_flag(flags, "empty_question")

    options = mcq.get("options")
    valid_options_list = isinstance(options, list)
    if not valid_options_list:
        errors.append("'options' must be a list of non-empty strings.")
        _add_flag(flags, "invalid_options")
    else:
        if len(options) < 2:
            errors.append("'options' must contain at least 2 choices.")
            _add_flag(flags, "insufficient_options")

        seen_options: set[str] = set()
        has_empty_option = False
        has_duplicate_option = False
        for idx, option in enumerate(options):
            if not isinstance(option, str) or not option.strip():
                errors.append(f"Option at index {idx} must be a non-empty string.")
                has_empty_option = True
                continue
            normalized = _normalize_option(option)
            if normalized in seen_options:
                has_duplicate_option = True
            seen_options.add(normalized)

        if has_empty_option:
            _add_flag(flags, "empty_option")
        if has_duplicate_option:
            warnings.append("Duplicate options detected after normalization.")
            _add_flag(flags, "duplicate_options")

    correct_index = mcq.get("correct_index")
    if isinstance(correct_index, bool) or not isinstance(correct_index, int):
        errors.append("'correct_index' must be a zero-based integer.")
        _add_flag(flags, "invalid_correct_index")
    elif valid_options_list and not (0 <= correct_index < len(options)):
        errors.append(
            f"'correct_index' ({correct_index}) is out of bounds for {len(options)} options."
        )
        _add_flag(flags, "correct_index_out_of_bounds")

    if "option_claims" in mcq and mcq["option_claims"] is not None:
        option_claims = mcq["option_claims"]
        if not isinstance(option_claims, list):
            errors.append("'option_claims' must be a list of non-empty strings.")
            _add_flag(flags, "invalid_option_claims")
        else:
            if valid_options_list and len(option_claims) != len(options):
                errors.append(
                    "'option_claims' length must match 'options' length."
                )
                _add_flag(flags, "invalid_option_claims")
            for idx, claim in enumerate(option_claims):
                if not isinstance(claim, str) or not claim.strip():
                    errors.append(
                        f"Option claim at index {idx} must be a non-empty string."
                    )
                    _add_flag(flags, "invalid_option_claims")
                    break

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "flags": flags,
    }
