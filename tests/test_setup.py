"""Initialization smoke tests for QuizGuard AI.

Shared file: coordinate changes across team members.
Verifies repository directory structure, module imports, shared function
contracts, and sample JSON files without downloading or loading AI models.
"""

import ast
import importlib
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_required_directories_and_files_exist() -> None:
    """Verify that the initialized repository contains all expected files."""
    expected_paths = [
        "app.py",
        ".gitignore",
        "requirements.txt",
        "README.md",
        ".streamlit/config.toml",
        "docs/PRD.md",
        "docs/architecture.md",
        "docs/data_contract.md",
        "sample_data/sample_mcqs.json",
        "sample_data/benchmark.json",
        "sample_data/.gitkeep",
        "ui/__init__.py",
        "ui/home.py",
        "ui/upload.py",
        "ui/workspace.py",
        "ui/results.py",
        "ui/analytics.py",
        "ui/components.py",
        "core/__init__.py",
        "core/document.py",
        "core/chunker.py",
        "core/embeddings.py",
        "core/retrieval.py",
        "core/validation.py",
        "core/grounding.py",
        "core/distractor.py",
        "core/recommendations.py",
        "core/verification.py",
    ]
    for relative_path in expected_paths:
        assert (PROJECT_ROOT / relative_path).exists(), f"Missing: {relative_path}"


def test_app_syntax_is_valid() -> None:
    """Verify app.py parses cleanly without executing Streamlit runtime."""
    app_source = (PROJECT_ROOT / "app.py").read_text(encoding="utf-8")
    ast.parse(app_source, filename="app.py")


def test_ui_modules_import_cleanly() -> None:
    """Verify UI placeholder modules can be imported without side effects."""
    for module_name in (
        "ui",
        "ui.home",
        "ui.upload",
        "ui.workspace",
        "ui.results",
        "ui.analytics",
        "ui.components",
    ):
        module = importlib.import_module(module_name)
        assert module is not None


def test_core_shared_function_contracts_exist() -> None:
    """Verify core modules import cleanly and expose contracted functions."""
    expected_contracts = {
        "core.document": ("extract_pdf", "process_text"),
        "core.chunker": ("create_chunks",),
        "core.embeddings": ("get_embedding_model", "encode_text"),
        "core.retrieval": ("build_document_index", "retrieve_evidence"),
        "core.validation": ("validate_mcq",),
        "core.distractor": ("analyze_distractors",),
        "core.grounding": ("verify_grounding", "detect_ambiguity"),
        "core.recommendations": ("generate_recommendations",),
        "core.verification": ("verify_mcq",),
    }
    for module_name, function_names in expected_contracts.items():
        try:
            module = importlib.import_module(module_name)
            for func_name in function_names:
                func = getattr(module, func_name, None)
                assert callable(func), f"Missing callable {module_name}.{func_name}"
        except ModuleNotFoundError as exc:
            if exc.name != "sentence_transformers":
                raise
            module_path = PROJECT_ROOT / (module_name.replace(".", "/") + ".py")
            tree = ast.parse(module_path.read_text(encoding="utf-8"), filename=str(module_path))
            defined_funcs = {
                node.name for node in tree.body if isinstance(node, ast.FunctionDef)
            }
            for func_name in function_names:
                assert func_name in defined_funcs, f"Missing def {module_name}.{func_name}"


def test_sample_data_json_contracts() -> None:
    """Verify sample_mcqs.json and benchmark.json are valid and match contracts."""
    sample_mcqs_path = PROJECT_ROOT / "sample_data" / "sample_mcqs.json"
    sample_mcqs = json.loads(sample_mcqs_path.read_text(encoding="utf-8"))
    assert isinstance(sample_mcqs, list)
    assert len(sample_mcqs) >= 1

    for mcq in sample_mcqs:
        assert isinstance(mcq["question_id"], str) and mcq["question_id"]
        assert isinstance(mcq["question"], str) and mcq["question"]
        assert isinstance(mcq["options"], list) and len(mcq["options"]) >= 2
        assert isinstance(mcq["correct_index"], int)
        assert 0 <= mcq["correct_index"] < len(mcq["options"])

    benchmark_path = PROJECT_ROOT / "sample_data" / "benchmark.json"
    benchmark = json.loads(benchmark_path.read_text(encoding="utf-8"))
    assert isinstance(benchmark, list)
    for item in benchmark:
        assert isinstance(item, dict)
        assert isinstance(item.get("question_id"), str) and item["question_id"]
        assert isinstance(item.get("question"), str) and item["question"]
        assert isinstance(item.get("options"), list) and len(item["options"]) == 4
        assert isinstance(item.get("correct_index"), int)
        assert 0 <= item["correct_index"] < 4
