# QuizGuard AI

**Source-Grounded MCQ & Distractor Verifier**  
*Every question backed by evidence. Every option built for learning.*

> **NextGen Hack 2026 | Problem Statement 08 | AI for Education**

---

## Overview

Auto-generated educational quizzes often contain hallucinated facts, unsupported answers, ambiguous questions, and weak distractors. **QuizGuard AI** allows educators and learners to upload educational PDFs or pasted text, submit multiple-choice questions (MCQs), retrieve exact supporting passages with page and character offsets, and evaluate factual grounding and distractor plausibility.

---

## Technology Stack

- **Python 3.11**
- **Streamlit** — Web application interface
- **pdfplumber** — Page-aware PDF text extraction
- **sentence-transformers** — Semantic embeddings
- **scikit-learn** — Similarity and scoring utilities
- **NumPy** & **pandas** — Numerical computation and tabular analytics
- **pytest** — Automated testing

---

## Project Structure

```text
Quiz-Guard-AI-/
├── app.py                      # Main Streamlit application (Member 1)
├── ui/                         # Streamlit UI pages & components (Member 1)
│   ├── __init__.py
│   ├── home.py
│   ├── upload.py
│   ├── workspace.py
│   ├── results.py
│   ├── analytics.py
│   └── components.py
├── core/                       # Backend intelligence & verification engines
│   ├── __init__.py
│   ├── document.py             # PDF & text extraction (Member 2)
│   ├── chunker.py              # Page-aware text chunking (Member 2)
│   ├── embeddings.py           # Sentence Transformer embeddings (Member 2)
│   ├── retrieval.py            # Document indexing & retrieval (Member 2)
│   ├── validation.py           # MCQ input validation (Member 3)
│   ├── grounding.py            # Factual support & ambiguity checks (Member 3)
│   ├── distractor.py           # Distractor plausibility scoring (Member 3)
│   ├── recommendations.py      # Improvement recommendations (Member 3)
│   └── verification.py         # Combined verification coordinator (Member 3)
├── tests/                      # Automated test suites
│   ├── __init__.py
│   ├── test_setup.py           # Shared initialization smoke tests
│   ├── test_document.py        # Member 2
│   ├── test_chunker.py         # Member 2
│   ├── test_retrieval.py       # Member 2
│   ├── test_distractor.py      # Member 3
│   ├── test_grounding.py       # Member 3
│   └── test_verification.py    # Member 3
├── sample_data/                # Sample inputs & evaluation datasets
│   ├── sample_mcqs.json
│   ├── benchmark.json
│   └── .gitkeep
├── docs/                       # Shared project documentation
│   ├── PRD.md
│   ├── architecture.md
│   └── data_contract.md
├── .streamlit/
│   └── config.toml             # Streamlit theme & upload configuration
├── .gitignore
└── requirements.txt
```

---

## Team Ownership

| Member | Role | Branch | Owned Files |
| :--- | :--- | :--- | :--- |
| **Member 1** | Streamlit Application Engineer | `feature/streamlit-ui` | `app.py`, `ui/`, `.streamlit/config.toml` |
| **Member 2** | Document Intelligence Engineer | `feature/document-engine` | `core/document.py`, `core/chunker.py`, `core/embeddings.py`, `core/retrieval.py`, `tests/test_document.py`, `tests/test_chunker.py`, `tests/test_retrieval.py` |
| **Member 3** | AI Verification Engineer | `feature/verification-engine` | `core/validation.py`, `core/grounding.py`, `core/distractor.py`, `core/recommendations.py`, `core/verification.py`, `tests/test_distractor.py`, `tests/test_grounding.py`, `tests/test_verification.py`, `sample_data/benchmark.json` |

See [`docs/data_contract.md`](docs/data_contract.md) for full ownership rules, shared function signatures, and JSON data contracts.

---

## Setup & Installation

### 1. Verify Prerequisites

```powershell
python --version   # Recommended: Python 3.11
pip --version
git --version
```

### 2. Create and Activate Virtual Environment

From the repository root:

```powershell
python -m venv .venv
```

**Windows PowerShell:**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
.venv\Scripts\activate.bat
```

**Linux / macOS:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Verify Installation

```powershell
python -m pip check
python -m streamlit version
```

---

## Running Checks and Application

### Check Python Syntax

```powershell
python -m compileall app.py ui core tests
```

### Run Tests

```powershell
python -m pytest -v
```

### Launch Streamlit App

```powershell
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser. Press `Ctrl+C` in the terminal to stop.

---

## Git Workflow

- `main`: Stable final submission branch
- `develop`: Integrated development branch
- `chore/project-initialization`: Initial project foundation branch (PR targets `develop`)
- `feature/streamlit-ui`: Member 1 feature branch
- `feature/document-engine`: Member 2 feature branch
- `feature/verification-engine`: Member 3 feature branch
