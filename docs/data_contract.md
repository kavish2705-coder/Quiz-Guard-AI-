# QuizGuard AI — File Ownership & Data Contracts

This document defines module ownership and the shared integration contracts across all three team members. Changes to shared files or contracts must be coordinated across the team.

---

## 1. File Ownership

### Member 1 — Streamlit Application Engineer (`feature/streamlit-ui`)

| File | Responsibility |
| :--- | :--- |
| `app.py` | Main Streamlit application entry point |
| `ui/__init__.py` | UI package initialization |
| `ui/home.py` | Landing page |
| `ui/upload.py` | PDF and text upload interface |
| `ui/workspace.py` | MCQ input workspace |
| `ui/results.py` | Verification results dashboard |
| `ui/analytics.py` | Analytics and report exports |
| `ui/components.py` | Reusable UI components |
| `.streamlit/config.toml` | Application theme and server upload configuration |

### Member 2 — Document Intelligence Engineer (`feature/document-engine`)

| File | Responsibility |
| :--- | :--- |
| `core/document.py` | PDF and text extraction |
| `core/chunker.py` | Page-aware text chunking |
| `core/embeddings.py` | Sentence Transformer model loading and embeddings |
| `core/retrieval.py` | Document indexing and semantic retrieval |
| `tests/test_document.py` | Document ingestion tests |
| `tests/test_chunker.py` | Chunking and source-span tests |
| `tests/test_retrieval.py` | Semantic retrieval tests |

### Member 3 — AI Verification Engineer (`feature/verification-engine`)

| File | Responsibility |
| :--- | :--- |
| `core/validation.py` | MCQ input validation |
| `core/grounding.py` | Factual support verification and ambiguity detection |
| `core/distractor.py` | Distractor plausibility scoring |
| `core/recommendations.py` | Improvement recommendations |
| `core/verification.py` | Combined verification coordinator |
| `tests/test_distractor.py` | Distractor scoring tests |
| `tests/test_grounding.py` | Factual grounding tests |
| `tests/test_verification.py` | Combined verification tests |
| `sample_data/benchmark.json` | Evaluation dataset |

### Shared Files (Coordinate Changes)

- `README.md`
- `requirements.txt`
- `.gitignore`
- `docs/` (`PRD.md`, `architecture.md`, `data_contract.md`)
- `sample_data/sample_mcqs.json`
- `tests/test_setup.py`

---

## 2. Shared Function Contracts

### Member 2 Functions

```python
extract_pdf(pdf_bytes)
process_text(text)
create_chunks(pages)
get_embedding_model()
encode_text(texts)
build_document_index(pages)
retrieve_evidence(query, document_index, top_k=3)
```

### Member 3 Functions

```python
validate_mcq(mcq)
analyze_distractors(mcq, evidence)
verify_grounding(mcq, evidence)
detect_ambiguity(mcq, evidence)
generate_recommendations(flags)
verify_mcq(mcq, document_index)
```

---

## 3. Shared Data Contracts

### 3.1 Shared MCQ Data Contract

```json
{
  "question_id": "q001",
  "question": "Which Python data type is immutable?",
  "options": [
    "List",
    "Tuple",
    "Dictionary",
    "Elephant"
  ],
  "correct_index": 1
}
```

- `correct_index` **must be zero-based** (e.g., `1` selects `"Tuple"`).
- An optional `option_claims` field (`list[str]`) may contain declarative statements corresponding to each answer option for NLI-based factual verification.

### 3.2 Shared Document Index Contract

```python
{
    "pages": [...],
    "chunks": [...],
    "embeddings": numpy_array,
}
```

### 3.3 Shared Evidence Contract

```json
{
  "chunk_id": "chunk_001",
  "page": 1,
  "char_start": 0,
  "char_end": 31,
  "text": "Tuples are immutable sequences.",
  "similarity": 0.87
}
```

- `char_start` and `char_end` refer to the original extracted page text (`char_start` inclusive, `char_end` exclusive).
- The `similarity` value above is illustrative only.

### 3.4 Shared Verification Result Contract

```json
{
  "question_id": "q001",
  "question": "Which Python data type is immutable?",
  "correct_answer": "Tuple",
  "grounding_status": "needs_review",
  "retrieval_score": 0.87,
  "evidence": [...],
  "distractors": [...],
  "distractor_quality": 65.0,
  "flags": [...],
  "recommendations": [...],
  "needs_review": true
}
```

- All example values above are illustrative data-contract examples and must never be displayed as actual verification results.
- **Semantic similarity must not be treated as factual correctness.**
