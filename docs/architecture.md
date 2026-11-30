# QuizGuard AI — System Architecture

## 1. Architectural Overview

QuizGuard AI uses a **single modular Python architecture** powered by Streamlit. No separate backend API server or external database is required; UI modules invoke backend functions directly through shared Python dictionaries and typed function contracts.

```text
+-------------------------------------------------------------------+
|                     Streamlit UI Layer (ui/)                      |
|   app.py -> home | upload | workspace | results | analytics       |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|             Verification Coordinator (core/verification.py)       |
+----------------+----------------------------------+---------------+
                 |                                  |
                 v                                  v
+----------------------------------+  +-----------------------------+
| Document Intelligence (Member 2) |  | AI Verification (Member 3)  |
| - core/document.py               |  | - core/validation.py        |
| - core/chunker.py                |  | - core/grounding.py         |
| - core/embeddings.py             |  | - core/distractor.py        |
| - core/retrieval.py              |  | - core/recommendations.py   |
+----------------------------------+  +-----------------------------+
```

## 2. Directory Purpose

| Directory | Purpose |
| :--- | :--- |
| `.streamlit/` | Streamlit theme colors, typography, and server upload configuration (`maxUploadSize = 10`). |
| `ui/` | Member 1's frontend page renderers (`home`, `upload`, `workspace`, `results`, `analytics`) and reusable `components`. |
| `core/` | Backend processing pipeline split between Member 2 (document intelligence) and Member 3 (AI verification). |
| `tests/` | `pytest` suites covering shared initialization smoke tests (`test_setup.py`) and per-module unit/integration tests. |
| `sample_data/` | Sample MCQ inputs (`sample_mcqs.json`) and evaluation benchmark dataset (`benchmark.json`). |
| `docs/` | Shared product requirements (`PRD.md`), architecture (`architecture.md`), and integration contracts (`data_contract.md`). |

## 3. Data Flow Pipeline

1. **Document Ingestion (`core/document.py`):** Converts PDF bytes (via `pdfplumber`) or raw pasted text into a list of page dictionaries.
2. **Page-Aware Chunking (`core/chunker.py`):** Splits pages into overlapping text chunks while preserving `page`, `char_start` (inclusive), and `char_end` (exclusive).
3. **Embedding & Indexing (`core/embeddings.py`, `core/retrieval.py`):** Encodes chunks using `sentence-transformers` and produces a `DocumentIndex` dictionary (`pages`, `chunks`, `embeddings`).
4. **Evidence Retrieval (`core/retrieval.py`):** Computes cosine similarity between query embeddings and chunk embeddings to return top-$k$ `Evidence` items.
5. **MCQ Validation (`core/validation.py`):** Validates question structure, options list, and zero-based `correct_index`.
6. **Grounding & Ambiguity (`core/grounding.py`):** Evaluates factual support (distinct from pure semantic similarity) and checks for multiple potentially valid options.
7. **Distractor Scoring (`core/distractor.py`):** Assesses distractor plausibility, relevance, parity, and duplicate/weak options.
8. **Recommendations & Coordination (`core/recommendations.py`, `core/verification.py`):** Aggregates flags into human-readable recommendations and returns the `VerificationResult` dictionary to the Streamlit UI.

## 4. Git Branching Architecture

```text
main (stable submission)
└── develop (integrated development)
    ├── chore/project-initialization
    ├── feature/streamlit-ui        (Member 1)
    ├── feature/document-engine     (Member 2)
    └── feature/verification-engine (Member 3)
```
