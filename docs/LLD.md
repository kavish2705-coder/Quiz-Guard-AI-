# QuizGuard AI — Low-Level Design (LLD)

**Source-Grounded MCQ & Distractor Verifier**  
*Every question backed by evidence. Every option built for learning.*

---

## Table of Contents

- [1. Document Overview](#1-document-overview)
- [2. Repository Structure](#2-repository-structure)
- [3. Module Dependency Design](#3-module-dependency-design)
- [4. Application Entry Point](#4-application-entry-point)
- [5. Presentation Module Design](#5-presentation-module-design)
- [6. Document Ingestion Design](#6-document-ingestion-design)
- [7. Chunking Algorithm Design](#7-chunking-algorithm-design)
- [8. Embedding Service Design](#8-embedding-service-design)
- [9. Document Indexing and Retrieval Design](#9-document-indexing-and-retrieval-design)
- [10. MCQ Validation Design](#10-mcq-validation-design)
- [11. Distractor Analysis Design](#11-distractor-analysis-design)
- [12. Weighted Scoring Algorithm](#12-weighted-scoring-algorithm)
- [13. Factual Grounding Design](#13-factual-grounding-design)
- [14. Ambiguity Detection Design](#14-ambiguity-detection-design)
- [15. Recommendation Engine Design](#15-recommendation-engine-design)
- [16. Verification Coordinator Design](#16-verification-coordinator-design)
- [17. Shared Data Contracts](#17-shared-data-contracts)
- [18. Public Function Reference](#18-public-function-reference)
- [19. Error Handling and Fallback Design](#19-error-handling-and-fallback-design)
- [20. Session State and Model Lifecycle](#20-session-state-and-model-lifecycle)
- [21. Computational Complexity](#21-computational-complexity)
- [22. Testing Design](#22-testing-design)
- [23. End-to-End Worked Example](#23-end-to-end-worked-example)
- [24. Implementation Limitations](#24-implementation-limitations)
- [25. Developer Extension Guide](#25-developer-extension-guide)
- [26. Conclusion](#26-conclusion)

---

## 1. Document Overview

- **Purpose:** Provide an implementation-level Low-Level Design (LLD) for QuizGuard AI grounded strictly in the current repository source code.
- **Scope:** Covers `app.py`, `ui/`, `core/`, `tests/`, `sample_data/`, and `.streamlit/config.toml`.
- **Intended Audience:** Hackathon evaluators, new Python/NLP contributors, and team members integrating Member 1 (UI), Member 2 (Document Intelligence), and Member 3 (AI Verification).
- **Relationship to PRD & HLD:** `docs/PRD.md` defines *what* the system must achieve; `docs/HLD.md` defines the three-layer monolith architecture; this document (`docs/LLD.md`) specifies *how* every module, function, formula, data contract, and error path works in code.

---

## 2. Repository Structure

```text
Quiz-Guard-AI-/
├── app.py                      # Streamlit entry point: page config, sidebar nav, routing
├── requirements.txt            # 7 unpinned Python dependencies
├── README.md                   # Project overview, setup, and run commands
├── .streamlit/
│   └── config.toml             # Dark theme, maxUploadSize = 10 MB, gatherUsageStats = false
├── ui/                         # Member 1: Presentation Layer (function-based renderers)
│   ├── __init__.py             # Exports render_home, render_upload, render_workspace, render_results, render_analytics, render_about
│   ├── home.py                 # Landing & About pages
│   ├── upload.py               # PDF & pasted-text source upload page
│   ├── workspace.py            # Single MCQ form & JSON batch uploader
│   ├── results.py              # Verification dashboard for grounding, evidence, distractors
│   ├── analytics.py            # Aggregate KPIs, charts, JSON & CSV exports
│   └── components.py           # Custom CSS, session state, UI widgets, backend adapters & preview fallback
├── core/                       # Backend Intelligence (function-based modules)
│   ├── __init__.py
│   ├── document.py             # Member 2: extract_pdf(), process_text()
│   ├── chunker.py              # Member 2: create_chunks()
│   ├── embeddings.py           # Member 2: get_embedding_model(), encode_text()
│   ├── retrieval.py            # Member 2: build_document_index(), retrieve_evidence()
│   ├── validation.py           # Member 3: normalize_option(), validate_mcq(), detect_duplicate_options()
│   ├── distractor.py           # Member 3: 5-component distractor scoring & overrides
│   ├── grounding.py            # Member 3: get_nli_model(), baseline_grounding(), verify_grounding(), detect_ambiguity()
│   ├── recommendations.py      # Member 3: generate_recommendations()
│   └── verification.py         # Member 3: verify_mcq() coordinator
├── tests/                      # Automated pytest suites (64 tests total)
│   ├── test_setup.py           # 5 smoke/contract tests
│   ├── test_document.py        # 8 PDF/text ingestion tests
│   ├── test_chunker.py         # 4 chunking & offset tests
│   ├── test_retrieval.py       # 8 indexing & retrieval tests
│   ├── test_distractor.py      # 11 distractor & parity tests
│   ├── test_grounding.py       # 12 NLI, baseline & ambiguity tests
│   └── test_verification.py    # 16 validation, recommendation & coordinator tests
├── sample_data/
│   ├── sample_mcqs.json        # 2 sample MCQs matching the shared contract
│   └── benchmark.json          # 40 Class 11 CS candidate MCQs (pending_human_review)
└── docs/
    ├── PRD.md                  # Product Requirements Document
    ├── HLD.md                  # High-Level Design
    ├── LLD.md                  # Low-Level Design (this file)
    ├── architecture.md         # Original architecture overview
    └── data_contract.md        # Shared ownership & JSON contracts
```

---

## 3. Module Dependency Design

All modules are **function-based** (no custom domain classes are defined in `core/` or `ui/`).

```mermaid
flowchart LR
    APP["app.py"] --> UIINIT["ui/__init__.py"]
    APP --> COMP["ui/components.py"]
    UIINIT --> HOME["ui/home.py"]
    UIINIT --> UPLOAD["ui/upload.py"]
    UIINIT --> WORK["ui/workspace.py"]
    UIINIT --> RES["ui/results.py"]
    UIINIT --> ANA["ui/analytics.py"]

    UPLOAD --> COMP
    WORK --> COMP
    RES --> COMP
    ANA --> COMP
    HOME --> COMP

    COMP -. "lazy import in try/except" .-> DOC["core/document.py"]
    COMP -. "lazy import in try/except" .-> RET["core/retrieval.py"]
    COMP -. "lazy import in try/except" .-> VER["core/verification.py"]

    RET --> CHK["core/chunker.py"]
    RET --> EMB["core/embeddings.py"]

    VER --> VAL["core/validation.py"]
    VER --> GRD["core/grounding.py"]
    VER --> DIS["core/distractor.py"]
    VER --> REC["core/recommendations.py"]

    GRD --> RET
    GRD --> VAL
    DIS --> EMB
    DIS --> VAL
```

**Public Entry Points & Integration Boundaries:**
- **UI $\rightarrow$ Document Engine:** `ui/components.py` calls `core.document.extract_pdf`, `core.document.process_text`, and `core.retrieval.build_document_index`.
- **UI $\rightarrow$ Verification Engine:** `ui/components.py` calls `core.verification.verify_mcq`.
- **Verification Engine $\rightarrow$ Document Engine:** `core.grounding` calls `core.retrieval.retrieve_evidence`; `core.distractor` calls `core.embeddings.encode_text`.

---

## 4. Application Entry Point

`app.py` (129 lines) orchestrates the Streamlit lifecycle on every rerun:

1. **Page Configuration:** `st.set_page_config(page_title="QuizGuard AI — MCQ & Distractor Verifier", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")`.
2. **Styling & State:** Calls `inject_custom_css()` and `init_session_state()` from `ui.components`.
3. **Navigation Synchronization:** Uses `pending_nav` pop + `st.radio(..., key="nav_radio", on_change=_on_nav_change)` over `PAGES` (`Home`, `Upload Source`, `MCQ Workspace`, `Verification Results`, `Analytics & Export`, `About`).
4. **Sidebar Status:** Reads `st.session_state["document_index"]`, `source_summary`, `source_name`, and `results`, escaping `source_name` with `html.escape()`.
5. **Routing:** Calls `render_workflow_stepper(current_page)` and dispatches to `render_home()`, `render_upload()`, `render_workspace()`, `render_results()`, `render_analytics()`, or `render_about()`.

---

## 5. Presentation Module Design

| Module | Key Functions | Inputs / State Dependencies | Outputs / Side Effects |
| :--- | :--- | :--- | :--- |
| `ui/home.py` | `render_home()`, `render_about()` | `navigate_to()` | Landing cards, workflow overview, navigation triggers |
| `ui/upload.py` | `render_upload()` | Uploaded PDF bytes or pasted text | Calls `process_pdf_source` / `process_pasted_source`; updates `document_index`, `source_summary`, `source_name` |
| `ui/workspace.py` | `render_workspace()`, `_render_single_mcq_tab()`, `_render_batch_mcq_tab()`, `_process_batch_records()` | `st.session_state["document_index"]`, form fields, JSON batch file | Calls `run_mcq_verification()`; appends/sets `st.session_state["results"]` |
| `ui/results.py` | `render_results()`, `render_single_result()` | `st.session_state["results"]` | Renders grounding badge, retrieval score, evidence spans, distractor score bars, flags, recommendations |
| `ui/analytics.py` | `render_analytics()`, `_to_json_safe()` | `st.session_state["results"]` | KPIs, pandas tables, JSON download, formula-safe CSV download (`sanitize_csv_cell`) |
| `ui/components.py` | `init_session_state()`, `process_pdf_source()`, `process_pasted_source()`, `validate_mcq_dict()`, `run_mcq_verification()`, `sanitize_csv_cell()` | Raw files, MCQs, `document_index` | Adapts backend calls; falls back to lexical preview mode (`is_mock=True`, `embeddings=None`) on `(NotImplementedError, ModuleNotFoundError, ImportError)` |

**Preview vs. Live Mode Note:** `ui/components.py::process_pdf_source()` and `process_pasted_source()` catch `(NotImplementedError, ModuleNotFoundError, ImportError)` and build a preview index (`is_mock=True, embeddings=None`). On the backend, `core/grounding.py::baseline_grounding()` explicitly rejects `is_mock=True` or `embeddings=None` with `"preview_document_index"` so preview indexes are never misrepresented as live vector indexes.

---

## 6. Document Ingestion Design

Implemented in `core/document.py`:
- **Constants:** `MAX_PDF_BYTES = 10 * 1024 * 1024` (10 MB), `MAX_PDF_PAGES = 50`.
- **`extract_pdf(pdf_bytes: bytes) -> list[dict]`:**
  1. Validates `isinstance(pdf_bytes, (bytes, bytearray))` and `1 <= len(pdf_bytes) <= MAX_PDF_BYTES`.
  2. Opens `BytesIO(bytes(pdf_bytes))` with `pdfplumber.open(...)`.
  3. Rejects 0-page PDFs or `len(pdf.pages) > 50` with `ValueError`.
  4. Iterates 1-based (`enumerate(pdf.pages, start=1)`), preserving blank page records (`{"page": page_num, "text": page.extract_text() or ""}`) without stripping whitespace.
  5. Catches `PDFPasswordIncorrect` $\rightarrow$ `ValueError("Password-protected PDFs are not supported...")`; raises `ValueError` if no page has non-whitespace text (scanned/OCR PDFs).
- **`process_text(text: str) -> list[dict]`:**
  - Validates `isinstance(text, str)` and `bool(text.strip())`, returning `[{"page": 1, "text": text}]` verbatim.

```python
from core.document import extract_pdf, process_text

pages = process_text("Tuples are immutable sequences in Python.")
# [{"page": 1, "text": "Tuples are immutable sequences in Python."}]
```

---

## 7. Chunking Algorithm Design

Implemented in `core/chunker.py` (`create_chunks`) and extended with token-limit splitting in `core/retrieval.py` (`_apply_token_limit_preflight`, `_split_oversized_chunk`):

- **Default Configuration:** `size = 120` words, `overlap = 30` words, `stride = size - overlap = 90` words.
- **Invariants:**
  1. Pages are processed independently (chunks never cross page boundaries).
  2. Word tokens are located via `re.finditer(r"\S+", text)`.
  3. `char_start = words[start].start()`, `char_end = words[end - 1].end()`, guaranteeing `page["text"][char_start:char_end] == chunk["text"]`.
  4. Empty/whitespace-only pages (`not words`) are skipped.
  5. **Token-Limit Preflight (`core/retrieval.py`):** If any chunk exceeds `model.max_seq_length` (checked via `tokenizer(text, add_special_tokens=True, truncation=False)`), `_split_oversized_chunk` uses binary search over word boundaries to slice the chunk while preserving exact `char_start + a_rel` and `char_start + b_rel` offsets, then renumbers `chunk_id` sequentially (`chunk_1`, `chunk_2`, ...).

```text
function create_chunks(pages, size=120, overlap=30):
    assert size > 0 and 0 <= overlap < size
    stride = size - overlap
    chunks = []
    for page in pages:
        words = regex_finditer(r"\S+", page.text)
        if empty(words): continue
        for start in range(0, len(words), stride):
            end = min(start + size, len(words))
            char_start = words[start].start()
            char_end = words[end - 1].end()
            chunks.append({
                "chunk_id": f"chunk_{len(chunks) + 1}",
                "page": page.page,
                "char_start": char_start,
                "char_end": char_end,
                "text": page.text[char_start:char_end],
            })
            if end == len(words): break
    return chunks
```

**Worked Example:** A 150-word page with `size=120, overlap=30` (`stride=90`) produces:
- `chunk_1`: words `[0..119]` (`120` words)
- `chunk_2`: words `[90..149]` (`60` words, overlapping words `90..119` with `chunk_1`), then loop terminates because `end == 150`.

```mermaid
flowchart LR
    P["Page Records"] --> W["Regex Word Spans (\\S+)"]
    W --> C["Sliding Window (size=120, overlap=30)"]
    C --> T["Token-Limit Preflight (max_seq_length)"]
    T -->|"<= limit"| K["Keep Chunk"]
    T -->|"> limit"| S["Binary-Search Word Split (Preserve Offsets)"]
    K --> R["Renumber chunk_1..chunk_N"]
    S --> R
```

**Complexity:** Let $P$ be pages, $W$ total words, $T$ total characters, $S_{\text{avg}}$ average words per chunk. `create_chunks` runs in $\mathcal{O}(T + W)$ time and $\mathcal{O}(W)$ word-span space (plus $\mathcal{O}(\text{chunks} \cdot S_{\text{avg}})$ output string slices).

---

## 8. Embedding Service Design

Implemented in `core/embeddings.py`:
- **Model:** `EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"` (`384`-dimensional dense vectors).
- **`get_embedding_model() -> SentenceTransformer`:** Decorated with `@lru_cache(maxsize=1)`; initializes `SentenceTransformer(EMBEDDING_MODEL_NAME, device="cpu")` lazily on first call and wraps exceptions in `RuntimeError`.
- **`encode_text(texts: Sequence[str]) -> np.ndarray`:**
  - Validates `isinstance(texts, (list, tuple))` and `len(texts) > 0`, and that every item is a non-empty `str`. Raises `ValueError` otherwise.
  - Calls `model.encode(list(texts), batch_size=32, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)`.
  - Returns `np.ndarray` of shape `(len(texts), 384)` with unit L2-norm rows.

---

## 9. Document Indexing and Retrieval Design

Implemented in `core/retrieval.py`:
- **`build_document_index(pages: list[dict]) -> dict`:**
  1. Calls `create_chunks(pages)` (raises `ValueError("No passages found.")` if empty).
  2. Runs `_apply_token_limit_preflight(chunks)`.
  3. Calls `embeddings = encode_text([c["text"] for c in chunks])` and verifies `len(embeddings) == len(chunks)` (else `RuntimeError`).
  4. Returns `{"pages": pages, "chunks": chunks, "embeddings": embeddings}`.
- **`retrieve_evidence(query: str, document_index: dict, top_k: int = 3) -> list[dict]`:**
  1. Validates non-empty `query`, positive non-bool `top_k`, and aligned non-empty `chunks` / `embeddings`.
  2. Encodes `query` via `encode_text([query])` (`(1, 384)`).
  3. Computes `scores = cosine_similarity(query_embedding, embeddings)[0]`:
     $$\text{cos}(\mathbf{q}, \mathbf{c}_i) = \frac{\mathbf{q} \cdot \mathbf{c}_i}{\|\mathbf{q}\|_2 \|\mathbf{c}_i\|_2}$$
     *(Since MiniLM outputs L2-normalized vectors, this simplifies to the dot product $\mathbf{q} \cdot \mathbf{c}_i$.)*
  4. Sorts descending via `np.argsort(-scores, kind="stable")`.
  5. **Overlap Diversification:** Greedily selects up to `k = min(top_k, len(chunks))` indices skipping candidates with `_heavily_overlaps(candidate, selected, threshold=0.5)` on the same page; if fewer than `k` remain, backfills from remaining top-ranked chunks.
  6. Returns `[{**chunks[idx], "similarity": float(scores[idx])}, ...]`.

**Numerical Example:** Given unit query $\mathbf{q} = [0.8, 0.6]$ and two unit chunks $\mathbf{c}_1 = [0.6, 0.8]$, $\mathbf{c}_2 = [0.0, 1.0]$:
- $\text{cos}(\mathbf{q}, \mathbf{c}_1) = 0.8(0.6) + 0.6(0.8) = 0.96$
- $\text{cos}(\mathbf{q}, \mathbf{c}_2) = 0.8(0.0) + 0.6(1.0) = 0.60$
- Ranking selects `c_1` (`0.96`), then `c_2` (`0.60`).

---

## 10. MCQ Validation Design

Implemented in `core/validation.py`:
- **Constants:** `EXPECTED_OPTION_COUNT = 4`, `MAX_QUESTION_ID_LENGTH = 100`, `MAX_QUESTION_LENGTH = 2000`, `MAX_OPTION_LENGTH = 500`, `MAX_CLAIM_LENGTH = 1000`.
- **`normalize_option(text: str) -> str`:** Applies `unicodedata.normalize("NFKC", text)` and collapses whitespace via `" ".join(nfkc.split())` while **preserving case** for programming tokens (`True` vs `true`, `list()` vs `List()`).
- **`validate_mcq(mcq: dict[str, Any]) -> None`:**
  - Rejects non-`dict` inputs and missing required keys (`question_id`, `question`, `options`, `correct_index`) with `ValueError`.
  - Rejects blank strings and strings exceeding max lengths.
  - Requires `options` to be a `list` of **exactly 4** non-empty strings.
  - Rejects `bool` (`isinstance(correct_index, bool)`) and out-of-range `correct_index` (`not 0 <= correct_index < 4`).
  - Validates optional `option_claims`: must be a `list` of 4 `str` items within `MAX_CLAIM_LENGTH`; empty strings (`""` / whitespace) are valid and represent unknown claims.
- **`detect_duplicate_options(mcq: dict[str, Any]) -> list[dict[str, Any]]`:**
  - Checks all $\binom{4}{2} = 6$ pairs via `itertools.combinations(range(4), 2)`:
    - `norm_i == norm_j` $\rightarrow$ `"duplicate_option"` warning.
    - `norm_i.casefold() == norm_j.casefold()` $\rightarrow$ `"case_only_duplicate"` warning.
  - Preserves original `indices`, `options`, and `involves_correct`.

---

## 11. Distractor Analysis Design

Implemented in `core/distractor.py`:

```mermaid
flowchart TD
    In["MCQ + Evidence + supported_option_indices"] --> Batch["Batch Encode: [question, correct_answer, opt_0..3, (source_context)]"]
    Batch --> Check{"Valid Finite Matrix (N x D, D>0)?"}
    Check -- "Yes (MiniLM)" --> Sim["cosine_similarity(vectors)"]
    Check -- "No (Stub / RuntimeError / NaN)" --> TF["TfidfVectorizer Fallback (degraded_mode=True)"]
    TF --> Sim
    Sim --> Comp["Compute 5 Components (0-100): relevance, similarity_quality, length_parity, structural_parity, uniqueness"]
    Comp --> Over{"Critical Override?"}
    Over -- "duplicate" --> Dup["quality_score=0.0, classification='duplicate'"]
    Over -- "potentially_equivalent or factually_supported" --> Amb["classification='potentially_ambiguous', flag='human_review_required'"]
    Over -- "None" --> W["Weighted Sum & Score Classification"]
```

1. **Semantic Relevance (`relevance`, 0–100):**
   $$\text{raw\_rel} = \begin{cases} 0.5 \cdot \text{sim}(d, q) + 0.5 \cdot \text{sim}(d, \text{ctx}) & \text{if source\_context is non-empty} \\ \text{sim}(d, q) & \text{otherwise} \end{cases}$$
   $$\text{relevance} = 100 \times \text{clamp}(\text{raw\_rel}, 0, 1)$$
   Flag `"unrelated"` if $\text{raw\_rel} < 0.25$ (`RELEVANCE_UNRELATED_THRESHOLD`).
2. **Moderate Answer-Relatedness (`similarity_quality`, 0–100):**
   $$\text{similarity\_quality} = 100 \times \text{clamp}\left(1 - \frac{|\text{sim}(d, a^*) - 0.65|}{0.65},\ 0,\ 1\right)$$
   Flag `"potentially_equivalent"` + `"human_review_required"` if $\text{sim}(d, a^*) > 0.92$ (`ANSWER_EQUIVALENCE_THRESHOLD`).
3. **Length Parity (`length_parity`, 0–100):** Uses median word count across all 4 options (or character count if all 4 options have 1 word):
   $$\text{length\_parity} = 100 \times \frac{\min(L_i, \text{median}(L))}{\max(L_i, \text{median}(L))}$$
   Flag `"length_imbalance"` if $< 50.0$ (`LENGTH_PARITY_THRESHOLD`).
4. **Structural Parity (`structural_parity`, 0–100):** Classifies each option into `numeric`, `code_like`, `sentence_like`, or `short_text`. Starts at `100.0`, subtracting `45.0` for format mismatch against majority (or `correct_index` on tie), and for non-`code_like`/non-`numeric` options subtracting `20.0` for terminal punctuation mismatch and `15.0` for capitalization mismatch. Flag `"structural_mismatch"` if $< 70.0$.
5. **Uniqueness (`uniqueness`, 0–100):** `0.0` if exact `"duplicate_option"`, `50.0` if `"case_only_duplicate"`, `40.0` if `answer_similarity > 0.92`, else `100.0`.

**Worked Calculation Check:** Given component scores `relevance=80`, `similarity_quality=70`, `length_parity=100`, `structural_parity=80`, `uniqueness=100`:
$$S = 80(0.30) + 70(0.30) + 100(0.15) + 80(0.15) + 100(0.10) = 24 + 21 + 15 + 12 + 10 = 82.0 \ (\text{strong})$$

---

## 12. Weighted Scoring Algorithm

Implemented in `compute_weighted_distractor_score()` and `classify_distractor()` in `core/distractor.py`:
- **Weights (`DISTRACTOR_WEIGHTS`):** `relevance: 0.30`, `similarity_quality: 0.30`, `length_parity: 0.15`, `structural_parity: 0.15`, `uniqueness: 0.10` (validated finite floats in `[0, 100]`, rejecting `bool`, `NaN`, `inf`).
- **Override Precedence:**
  1. `"duplicate"` in `flags` $\rightarrow$ `quality_score = 0.0`, `classification = "duplicate"`.
  2. `"potentially_equivalent"` or `"factually_supported"` in `flags` $\rightarrow$ `classification = "potentially_ambiguous"`.
  3. Score $\ge 75.0$ $\rightarrow$ `"strong"`.
  4. $50.0 \le \text{Score} < 75.0$ $\rightarrow$ `"needs_improvement"`.
  5. Score $< 50.0$ $\rightarrow$ `"weak"`.

> **Important:** These scores are pedagogical/structural heuristics, not probabilities of factual correctness.

---

## 13. Factual Grounding Design

Implemented in `core/grounding.py`:
- **Model:** `NLI_MODEL_NAME = "cross-encoder/nli-deberta-v3-small"` loaded via `get_nli_model()` (`@lru_cache(maxsize=1)`, `device="cpu"`).
- **Label Mapping & Activation:** `_extract_nli_label_indices()` reads `model.model.config.id2label` (`{0: 'contradiction', 1: 'entailment', 2: 'neutral'}`). `_to_probabilities()` applies numerically stable softmax only when outputs are raw logits (not already in `[0, 1]` summing to `1.0`).
- **Hypotheses & Premises:** Uses manually supplied `option_claims[idx]` as hypothesis and exact retrieved `ev["text"]` as premise. Never concatenates `question + answer` to invent an NLI hypothesis.
- **Thresholds & Aggregation (`NLI_ENTAILMENT_THRESHOLD = 0.80`, `NLI_CONTRADICTION_THRESHOLD = 0.80`):**

```mermaid
flowchart TD
    Start["verify_grounding(mcq, evidence)"] --> Ev{"evidence non-empty?"}
    Ev -- "No" --> Insuf1["insufficient_evidence (needs_review=True)"]
    Ev -- "Yes" --> Claim{"option_claims[correct_index] non-empty?"}
    Claim -- "No" --> Miss["needs_review (flag: missing_option_claim)"]
    Claim -- "Yes" --> NLI["Run CrossEncoder NLI on (passage, claim) pairs"]
    NLI -- "Exception / Bad id2label" --> Fail["needs_review (flag: nli_unavailable)"]
    NLI -- "OK" --> Agg{"Compare max entailment & max contradiction vs 0.80"}
    Agg -- "Both >= 0.80" --> Conf["needs_review (flag: conflicting_evidence)"]
    Agg -- "Only contradiction >= 0.80" --> Con["contradicted (flag: contradicted_by_evidence)"]
    Agg -- "Only entailment >= 0.80" --> Sup["supported"]
    Agg -- "Neither >= 0.80" --> Insuf2["insufficient_evidence (needs_review=True)"]
    Sup --> Cpx{"_is_complex_reasoning_question()?"}
    Cpx -- "Yes" --> CpxFlag["Add complex_reasoning_caution + needs_review=True"]
    Cpx -- "No" --> Clean["needs_review=False"]
```

---

## 14. Ambiguity Detection Design

Implemented in `core/grounding.py::detect_ambiguity(mcq, evidence, *, document_index=None, marked_grounding=None, ...)`:
1. Validates `mcq` via `validate_mcq(mcq)` and iterates over all 4 options (`0..3`), preserving original indices.
2. Reuses `marked_grounding` for `correct_index` when supplied; for other options, retrieves independent top-3 evidence if `document_index` is a valid `dict` (falling back to `evidence` if retrieval raises `NotImplementedError`, or marking `partially_evaluated=True` on error).
3. Evaluates each `option_claims[idx]` with `_evaluate_claim_with_nli()`.
4. **Flags:**
   - `"supported_distractor"` if any non-marked option is `"supported"`.
   - `"multiple_supported_options"` **only** if `len(supported_indices) >= 2`.
   - `"ambiguity_not_fully_evaluated"` if any option had missing claims, retrieval errors, or NLI unavailability.
5. An unverified or neutral distractor is never marked proven false.

---

## 15. Recommendation Engine Design

Implemented in `core/recommendations.py::generate_recommendations(flags, distractors=None)`:
- Maps 23 stable flag codes (`_FLAG_RECOMMENDATIONS`) to actionable educator messages.
- `_indices_for_flag()` inspects `distractors` (mapping overall flags like `weak_distractor` $\rightarrow$ `unrelated` and `duplicate_options` $\rightarrow$ `duplicate`/`duplicate_option`) to append `(option index: ...)`.
- Unknown flags fall back to `f"Review diagnostic flag '{flag}' and inspect the MCQ."`.
- Preserves order and deduplicates identical messages via a `seen` set.

---

## 16. Verification Coordinator Design

Implemented in `core/verification.py::verify_mcq(mcq, document_index)`:

```mermaid
sequenceDiagram
    participant Caller as Caller / ui/components.py
    participant Ver as core.verification.verify_mcq
    participant Val as core.validation
    participant Grd as core.grounding
    participant Dis as core.distractor
    participant Rec as core.recommendations

    Caller->>Ver: verify_mcq(mcq, document_index)
    Ver->>Val: validate_mcq(mcq)
    alt ValueError
        Ver-->>Caller: 11-field error report (needs_review=True)
    else Valid
        Ver->>Val: detect_duplicate_options(mcq)
        Ver->>Grd: baseline_grounding(mcq, document_index, top_k=3)
        alt retrieval_blocked (missing/preview/failed)
            Note over Ver: Preserve needs_review & retrieval flags; skip NLI
        else evidence retrieved
            Ver->>Grd: verify_grounding(mcq, evidence)
            Ver->>Grd: detect_ambiguity(mcq, evidence, document_index, marked_grounding)
        end
        Ver->>Dis: analyze_distractors(mcq, evidence, supported_option_indices)
        Ver->>Rec: generate_recommendations(flags, distractors)
        Ver-->>Caller: VerificationResult (11 core fields + grounding_details + ambiguity_details)
    end
```

---

## 17. Shared Data Contracts

### 17.1 MCQ Input
```json
{
  "question_id": "q001",
  "question": "Which Python data type is immutable?",
  "options": ["List", "Tuple", "Dictionary", "Elephant"],
  "correct_index": 1,
  "option_claims": [
    "Lists are immutable.",
    "Tuples are immutable.",
    "Dictionaries are immutable.",
    "Elephants are immutable."
  ]
}
```
- `question_id` (`str`, required, $\le 100$ chars), `question` (`str`, required, $\le 2000$ chars), `options` (`list[str]`, required, length 4, each $\le 500$ chars), `correct_index` (`int`, required, `0..3`, non-bool), `option_claims` (`list[str] | None`, optional, length 4, empty string allowed = unknown).

### 17.2 Source Page, Chunk, Document Index & Evidence
- **Source Page:** `{"page": 1, "text": "..."}` (`page` is 1-based `int` in `core/document.py`).
- **Document Chunk:** `{"chunk_id": "chunk_1", "page": 1, "char_start": 0, "char_end": 41, "text": "Tuples are immutable sequences in Python."}`.
- **Document Index (Python dict with NumPy array):**
  ```python
  {
      "pages": [{"page": 1, "text": "..."}],
      "chunks": [{"chunk_id": "chunk_1", "page": 1, "char_start": 0, "char_end": 41, "text": "..."}],
      "embeddings": np.ndarray,  # shape (num_chunks, 384), dtype float32, L2-normalized
  }
  ```
- **Evidence Record:** `{"chunk_id": "chunk_1", "page": 1, "char_start": 0, "char_end": 41, "text": "...", "similarity": 0.89}`.

### 17.3 Final Verification Result (`verify_mcq`)
```json
{
  "question_id": "q001",
  "question": "Which Python data type is immutable?",
  "correct_answer": "Tuple",
  "grounding_status": "supported",
  "retrieval_score": 0.89,
  "evidence": [
    {
      "chunk_id": "chunk_1",
      "page": 1,
      "char_start": 0,
      "char_end": 41,
      "text": "Tuples are immutable sequences in Python.",
      "similarity": 0.89
    }
  ],
  "distractors": [
    {
      "option_index": 0,
      "option": "List",
      "quality_score": 82.0,
      "classification": "strong",
      "component_scores": {
        "relevance": 80.0,
        "similarity_quality": 70.0,
        "length_parity": 100.0,
        "structural_parity": 80.0,
        "uniqueness": 100.0
      },
      "flags": [],
      "recommendation": "Distractor 'List' is well-formed and plausible.",
      "raw_diagnostics": {
        "format": "short_text",
        "question_similarity": 0.76,
        "context_similarity": 0.84,
        "raw_relevance": 0.80,
        "answer_similarity": 0.455
      }
    }
  ],
  "distractor_quality": 82.0,
  "flags": [],
  "recommendations": [],
  "needs_review": false,
  "is_mock": false,
  "degraded_mode": false,
  "grounding_details": {
    "entailment_score": 0.99,
    "contradiction_score": 0.0,
    "review_reasons": [],
    "evidence_predictions": []
  },
  "ambiguity_details": {
    "is_ambiguous": false,
    "multiple_correct_answers": false,
    "supported_option_indices": [1],
    "ambiguous_options": [],
    "per_option_results": [],
    "partially_evaluated": false,
    "review_reasons": []
  }
}
```
*(Illustrative contract example; `distractors` always contains 3 items for valid MCQs.)*

---

## 18. Public Function Reference

| Module | Function | Exact Signature | Returns | Key Exceptions |
| :--- | :--- | :--- | :--- | :--- |
| `core.document` | `extract_pdf` | `extract_pdf(pdf_bytes: bytes) -> list[dict]` | List of `{"page", "text"}` | `ValueError` |
| `core.document` | `process_text` | `process_text(text: str) -> list[dict]` | `[{"page": 1, "text": text}]` | `ValueError` |
| `core.chunker` | `create_chunks` | `create_chunks(pages: list[dict], size: int = 120, overlap: int = 30) -> list[dict]` | List of chunk dicts | `ValueError` |
| `core.embeddings` | `get_embedding_model` | `get_embedding_model() -> SentenceTransformer` | Cached MiniLM model | `RuntimeError` |
| `core.embeddings` | `encode_text` | `encode_text(texts: Sequence[str]) -> np.ndarray` | `(N, 384)` float array | `ValueError`, `RuntimeError` |
| `core.retrieval` | `build_document_index` | `build_document_index(pages: list[dict]) -> dict` | `{"pages", "chunks", "embeddings"}` | `ValueError`, `RuntimeError` |
| `core.retrieval` | `retrieve_evidence` | `retrieve_evidence(query: str, document_index: dict, top_k: int = 3) -> list[dict]` | Top-$k$ `Evidence` dicts | `ValueError` |
| `core.validation` | `normalize_option` | `normalize_option(text: str) -> str` | NFKC/whitespace-normalized `str` | — |
| `core.validation` | `validate_mcq` | `validate_mcq(mcq: dict[str, Any]) -> None` | `None` | `ValueError` |
| `core.validation` | `detect_duplicate_options` | `detect_duplicate_options(mcq: dict[str, Any]) -> list[dict[str, Any]]` | List of duplicate warnings | `ValueError` |
| `core.distractor` | `compute_length_parity` | `compute_length_parity(options: list[str]) -> list[float]` | `0–100` length parity scores | — |
| `core.distractor` | `classify_option_format` | `classify_option_format(text: str) -> str` | `numeric` / `code_like` / `sentence_like` / `short_text` | — |
| `core.distractor` | `compute_structural_parity` | `compute_structural_parity(options: list[str], correct_index: int, *, ...) -> tuple[list[float], list[str]]` | `(scores, formats)` tuple | — |
| `core.distractor` | `compute_weighted_distractor_score` | `compute_weighted_distractor_score(component_scores: dict[str, float]) -> float` | Score in `[0.0, 100.0]` | `ValueError` |
| `core.distractor` | `classify_distractor` | `classify_distractor(score: float, flags: list[str] \| None = None) -> str` | Classification label | — |
| `core.distractor` | `analyze_distractors` | `analyze_distractors(mcq: dict[str, Any], evidence: list[dict[str, Any]], *, ...) -> dict[str, Any]` | Distractor report dict | `ValueError` |
| `core.grounding` | `get_nli_model` | `get_nli_model() -> Any` | Cached CPU `CrossEncoder` | `Exception` (caught in callers) |
| `core.grounding` | `baseline_grounding` | `baseline_grounding(mcq: dict[str, Any], document_index: dict[str, Any] \| None, *, top_k: int = 3) -> dict[str, Any]` | Baseline grounding dict | `ValueError` |
| `core.grounding` | `verify_grounding` | `verify_grounding(mcq: dict[str, Any], evidence: list[dict[str, Any]], *, ...) -> dict[str, Any]` | NLI grounding dict | — |
| `core.grounding` | `detect_ambiguity` | `detect_ambiguity(mcq: dict[str, Any], evidence: list[dict[str, Any]], *, ...) -> dict[str, Any]` | Per-option ambiguity dict | `ValueError` |
| `core.recommendations` | `generate_recommendations` | `generate_recommendations(flags: list[str], distractors: list[dict[str, Any]] \| None = None) -> list[str]` | Deduplicated `list[str]` | — |
| `core.verification` | `verify_mcq` | `verify_mcq(mcq: dict[str, Any], document_index: dict[str, Any] \| None) -> dict[str, Any]` | Full verification report | — (returns error report) |

---

## 19. Error Handling and Fallback Design

```mermaid
flowchart TD
    Req["Incoming Verification Request"] --> Val{"validate_mcq()"}
    Val -- "ValueError" --> ErrVal["Return needs_review=True + invalid_mcq_schema"]
    Val -- "OK" --> Idx{"document_index valid & live?"}
    Idx -- "None / is_mock=True / embeddings=None" --> ErrIdx["Preserve needs_review=True (missing_document_index / preview_document_index)"]
    Idx -- "Live Index" --> Ret{"retrieve_evidence()"}
    Ret -- "Exception / NotImplementedError" --> ErrRet["Preserve needs_review=True (retrieval_failed / retrieval_unavailable)"]
    Ret -- "Passages Returned" --> NLI{"NLI Verification"}
    NLI -- "Missing claim / NLI Exception" --> ErrNLI["Fallback needs_review=True (missing_option_claim / nli_unavailable)"]
    NLI -- "Succeeded" --> NLIOut["supported / contradicted / needs_review / insufficient_evidence"]
    ErrIdx --> Dis["analyze_distractors()"]
    ErrRet --> Dis
    ErrNLI --> Dis
    NLIOut --> Dis
    Dis --> Emb{"encode_text() valid & finite?"}
    Emb -- "No" --> TF["TF-IDF Fallback (degraded_mode=True, tfidf_degraded_mode)"]
    Emb -- "Yes" --> Done["Final VerificationResult"]
    TF --> Done
```

- **Unavailable Inference vs. Insufficient Evidence:**
  - `missing_document_index`, `preview_document_index`, `retrieval_unavailable`, `retrieval_failed`, `missing_option_claim`, and `nli_unavailable` **always** resolve to `grounding_status="needs_review"` with `needs_review=True`.
  - `insufficient_evidence` is emitted **only** when retrieval succeeded and NLI evaluated passages as neutral/below `0.80` (or when `verify_grounding` is called directly with `evidence=[]`).
- **Degraded Embedding Fallback:** `core/distractor.py::_encode_batch()` catches `(NotImplementedError, RuntimeError, OSError, ValueError)` and rejects non-finite or zero-width matrices, switching to `TfidfVectorizer` with `degraded_mode=True` and `"tfidf_degraded_mode"`.

---

## 20. Session State and Model Lifecycle

- **Global Model Cache:** `get_embedding_model()` and `get_nli_model()` use `@lru_cache(maxsize=1)`, persisting across Streamlit reruns for the lifetime of the Python process.
- **Session State (`st.session_state`):** `init_session_state()` initializes `current_page`, `document_index`, `source_summary`, `source_name`, and `results`. Re-uploading a source replaces `document_index` and `source_summary` for that browser session only.

---

## 21. Computational Complexity

Let $W$ = source words, $C$ = number of chunks, $D = 384$ = embedding dimension, $k = 3$ = retrieved passages, $O = 4$ = options, and $T_{\text{seq}} \le 512$ = max token length.

| Operation | Time Complexity | Space Complexity | Notes |
| :--- | :--- | :--- | :--- |
| `create_chunks` | $\mathcal{O}(\text{chars} + W)$ | $\mathcal{O}(W)$ | Linear regex scan + word-window slicing |
| `detect_duplicate_options` | $\mathcal{O}(\binom{4}{2} \cdot L_{\text{opt}}) = \mathcal{O}(L_{\text{opt}})$ | $\mathcal{O}(L_{\text{opt}})$ | Fixed 6 pairs; $L_{\text{opt}}$ = max option length |
| `retrieve_evidence` | $\mathcal{O}(C \cdot D + C \log C)$ | $\mathcal{O}(C \cdot D)$ | Dense cosine similarity + stable sort |
| `analyze_distractors` | $\mathcal{O}(O^2 \cdot D + T_{\text{batch}})$ | $\mathcal{O}(O \cdot D)$ | Fixed $6\text{–}7$ texts in MiniLM batch (or TF-IDF fallback) |
| `verify_grounding` / `detect_ambiguity` | $N_{\text{pairs}} \le 4k$ CrossEncoder passes | $\mathcal{O}(N_{\text{pairs}} \cdot T_{\text{seq}})$ | Transformer self-attention scales with sequence length $T_{\text{seq}}$; measured CPU warm mean for full verification on 1-passage benchmark items was `273.19 ms` |

---

## 22. Testing Design

The repository contains **64 test functions** across 7 files:
- `tests/test_setup.py` (5), `tests/test_document.py` (8), `tests/test_chunker.py` (4), `tests/test_retrieval.py` (8) — covering setup contracts, PDF/text limits, offset chunking, and retrieval. *(Not re-run in this documentation turn.)*
- `tests/test_distractor.py` (11), `tests/test_grounding.py` (12), `tests/test_verification.py` (16) — **39 tests executed and passed (`39 passed in 150.29s`)** earlier on `develop`, including mocked unit tests, boundary tests (`49.99`, `50.0`, `74.99`, `75.0`), failure-path tests, and real MiniLM/retrieval/DeBERTa-NLI smoke tests.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_distractor.py tests/test_grounding.py tests/test_verification.py -v
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 23. End-to-End Worked Example

**Source:** `"Tuples and strings are immutable; lists and dictionaries are mutable."`  
**MCQ:** `"Which Python data type is immutable?"` | Options: `["Tuple", "String", "List", "Dictionary"]` | `correct_index: 0` | `option_claims: ["Tuples are immutable.", "Strings are immutable.", "Lists are immutable.", "Dictionaries are immutable."]`

1. `process_text(source)` $\rightarrow$ `[{"page": 1, "text": "..."}]`.
2. `build_document_index(pages)` $\rightarrow$ 1 chunk (`chunk_1`, `char_start=0`, `char_end=68`), `embeddings` shape `(1, 384)`.
3. `verify_mcq(mcq, index)`:
   - `validate_mcq(mcq)` $\rightarrow$ `None` (valid); `detect_duplicate_options(mcq)` $\rightarrow$ `[]`.
   - `baseline_grounding` $\rightarrow$ retrieves `chunk_1` with `similarity` (illustrative `0.90`).
   - `verify_grounding` $\rightarrow$ NLI entails `"Tuples are immutable."` $\rightarrow$ `grounding_status="supported"`.
   - `detect_ambiguity` $\rightarrow$ NLI also entails `"Strings are immutable."` (index `1`) $\rightarrow$ `supported_distractor`, `multiple_supported_options`.
   - `analyze_distractors` $\rightarrow$ overrides `"String"` to `classification="potentially_ambiguous"` with `"factually_supported"` and `"human_review_required"`, while scoring `"List"` and `"Dictionary"` normally.
   - `generate_recommendations` $\rightarrow$ advises reviewing `"String"` (`option index: 1`) and stem ambiguity; `needs_review=True`, `correct_answer="Tuple"` preserved.

---

## 24. Implementation Limitations

1. **Experimental Heuristic Thresholds:** `0.25`, `0.65`, `0.80`, and `0.92` are provisional and require calibration against human-reviewed `sample_data/benchmark.json` labels.
2. **Manual `option_claims` Requirement:** NLI verification requires aligned declarative claims; omitting them triggers `missing_option_claim` (`needs_review=True`).
3. **Frontend Adapter Drift (`ui/components.py`):** `readable_pages` includes blank PDF pages, `validate_mcq_dict()` uses `str(...)` coercion instead of `core.validation.validate_mcq()`, and `ui/results.py` does not yet render `grounding_details` / `ambiguity_details`.
4. **No OCR / 512-Token NLI Cap:** Image-only PDFs are rejected, and NLI truncates inputs exceeding 512 tokens.

---

## 25. Developer Extension Guide

1. **Adding a Distractor Component:** Add a pure `0–100` helper in `core/distractor.py`, update `DISTRACTOR_WEIGHTS` (maintaining sum `== 1.0`), include it in `component_scores`, and add boundary tests in `tests/test_distractor.py`.
2. **Swapping or Extending Models:** Keep lazy `@lru_cache(maxsize=1)` loaders in `core/embeddings.py` / `core/grounding.py`, verify `config.id2label` dynamically, and preserve `NotImplementedError`/`RuntimeError` fallbacks.
3. **Supporting New Question Types:** Add new schema validators behind a versioned/optional field in `core/validation.py` without breaking existing 4-option `validate_mcq` tests.

---

## 26. Conclusion

QuizGuard AI's low-level design achieves a clean, testable separation between PDF/text chunking, MiniLM vector retrieval, DeBERTa NLI verification, and 5-component distractor scoring. By preserving exact source offsets, enforcing strict contracts, and surfacing `needs_review` on uncertainty or degraded fallbacks, the codebase provides a solid foundation for hackathon demonstration and future educational QA enhancements.
