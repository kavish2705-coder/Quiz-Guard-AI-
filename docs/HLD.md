# QuizGuard AI — High-Level Design (HLD)

**Source-Grounded MCQ & Distractor Verifier**  
*Every question backed by evidence. Every option built for learning.*

---

## Table of Contents

- [1. Document Overview](#1-document-overview)
- [2. System Overview](#2-system-overview)
- [3. Architectural Goals](#3-architectural-goals)
- [4. System Context Diagram](#4-system-context-diagram)
- [5. High-Level Architecture](#5-high-level-architecture)
- [6. Presentation Layer](#6-presentation-layer)
- [7. Document Intelligence Layer](#7-document-intelligence-layer)
- [8. AI Verification Layer](#8-ai-verification-layer)
- [9. Technology Stack](#9-technology-stack)
- [10. End-to-End System Data Flow](#10-end-to-end-system-data-flow)
- [11. AI Model Architecture](#11-ai-model-architecture)
- [12. Data Architecture](#12-data-architecture)
- [13. State Management and Caching](#13-state-management-and-caching)
- [14. Integration Architecture](#14-integration-architecture)
- [15. Error Handling and Fault Tolerance](#15-error-handling-and-fault-tolerance)
- [16. Security and Privacy Architecture](#16-security-and-privacy-architecture)
- [17. Performance and Scalability](#17-performance-and-scalability)
- [18. Deployment Architecture](#18-deployment-architecture)
- [19. Architectural Decisions and Trade-offs](#19-architectural-decisions-and-trade-offs)
- [20. High-Level Testing Strategy](#20-high-level-testing-strategy)
- [21. Current Limitations](#21-current-limitations)
- [22. Future Architecture](#22-future-architecture)
- [23. Conclusion](#23-conclusion)

---

## 1. Document Overview

| Field | Details |
| :--- | :--- |
| **Project Name** | QuizGuard AI — Source-Grounded MCQ & Distractor Verifier |
| **Hackathon / Problem Statement** | NextGen Hack 2026 — Problem Statement 08 (PS-08), AI for Education |
| **Document Purpose** | Define the system architecture, component responsibilities, data flow, AI model integration, error-handling fallbacks, and deployment model based on the repository implementation |
| **Scope** | Single-process Python/Streamlit application (`app.py`, `ui/`, `core/`, `tests/`, `sample_data/`) |
| **Version** | 2.0 (Aligned with current repository and `docs/PRD.md`) |
| **Architecture Status** | Core backend and UI modules implemented; final UI–backend alignment and dependency pinning in progress |

---

## 2. System Overview

QuizGuard AI is a **single-application modular Python system** built with Streamlit. Users upload an educational PDF or paste reference text, submit single 4-option multiple-choice questions (MCQs) or JSON batches, and receive evidence-backed factual grounding verdicts, multi-answer ambiguity alerts, 5-component distractor quality scores, and actionable revision recommendations.

Key architectural requirements driving the design:
- **Zero separate backend servers or databases:** UI renderers invoke Python backend functions directly through typed dictionaries and function contracts.
- **Strict source traceability:** Every retrieved passage retains `chunk_id`, `page`, `char_start` (inclusive), and `char_end` (exclusive).
- **Separation of relatedness and truth:** Dense bi-encoder embeddings (`all-MiniLM-L6-v2`) handle semantic retrieval and distractor topicality, while a Natural Language Inference CrossEncoder (`nli-deberta-v3-small`) evaluates factual entailment and contradiction.
- **Conservative human-in-the-loop fallbacks:** Missing claims, model load failures, preview indexes, or conflicting passages surface `needs_review=True` rather than fabricating support.

---

## 3. Architectural Goals

1. **Simplicity:** Single Python process (`streamlit run app.py`) with no REST/gRPC boilerplate, message queues, or external vector stores.
2. **Modularity:** Clean three-layer package separation (`ui/`, Document Intelligence in `core/`, AI Verification in `core/`) aligned with three-member ownership boundaries.
3. **Explainability:** Surface raw cosine similarities, per-component distractor scores, per-option NLI predictions, and exact page/character offsets.
4. **Maintainability:** Shared JSON/dict contracts (`docs/data_contract.md`) and unit/integration tests (`tests/`) allow each layer to be tested independently with mocks or live models.
5. **Local CPU Inference:** Cached CPU-only execution (`device="cpu"`) with `@lru_cache(maxsize=1)` for both Sentence Transformers models.
6. **Minimal Infrastructure:** Runs locally in a single Python virtual environment (`.venv`) with `pdfplumber`, `sentence-transformers`, `scikit-learn`, `NumPy`, and `pandas`.

---

## 4. System Context Diagram

The system operates locally during runtime. External network access is required **only on first run** to download pretrained Hugging Face weights if they are not already cached locally.

```mermaid
flowchart LR
    User["Educators, Professors & Students"]
    PDF["Educational Sources (PDF <= 10 MB / 50 pages or Pasted Text)"]
    MCQ["MCQ Inputs (Single Form or JSON Batch)"]
    App["QuizGuard AI (Local Streamlit + Python Process)"]
    Reports["Verification Reports, Analytics & JSON/CSV Exports"]
    HF["Hugging Face Hub (Initial Model Download Only: MiniLM & DeBERTa NLI)"]

    User -->|"Uploads / pastes"| PDF
    User -->|"Submits"| MCQ
    PDF --> App
    MCQ --> App
    App -->|"Displays & exports"| Reports
    Reports --> User
    HF -.->|"One-time weight download (cached locally)" .-> App
```

---

## 5. High-Level Architecture

QuizGuard AI is organized into three cohesive layers inside a single Python runtime:

```mermaid
flowchart TB
    subgraph Presentation["Presentation Layer (app.py & ui/)"]
        APP["app.py (Sidebar, Navigation, Session State)"]
        HOME["ui/home.py (render_home, render_about)"]
        UPLOAD["ui/upload.py (render_upload)"]
        WORK["ui/workspace.py (render_workspace)"]
        RES["ui/results.py (render_results)"]
        ANA["ui/analytics.py (render_analytics)"]
        COMP["ui/components.py (CSS, KPIs, Adapters, Preview Fallback)"]
    end

    subgraph DocIntel["Document Intelligence Layer (Member 2 — core/)"]
        DOC["core/document.py (extract_pdf, process_text)"]
        CHK["core/chunker.py (create_chunks)"]
        EMB["core/embeddings.py (get_embedding_model, encode_text)"]
        RET["core/retrieval.py (build_document_index, retrieve_evidence)"]
    end

    subgraph Verification["AI Verification Layer (Member 3 — core/)"]
        VAL["core/validation.py (validate_mcq, normalize_option, detect_duplicate_options)"]
        GRD["core/grounding.py (get_nli_model, baseline_grounding, verify_grounding, detect_ambiguity)"]
        DIS["core/distractor.py (analyze_distractors, compute_weighted_distractor_score)"]
        REC["core/recommendations.py (generate_recommendations)"]
        VER["core/verification.py (verify_mcq)"]
    end

    APP --> HOME
    APP --> UPLOAD
    APP --> WORK
    APP --> RES
    APP --> ANA
    UPLOAD --> COMP
    WORK --> COMP
    RES --> COMP
    ANA --> COMP

    COMP -->|"process_pdf_source / process_pasted_source"| DOC
    COMP -->|"build_document_index"| RET
    COMP -->|"run_mcq_verification"| VER

    RET --> CHK
    RET --> EMB
    VER --> VAL
    VER --> GRD
    VER --> DIS
    VER --> REC
    GRD -->|"retrieve_evidence"| RET
    DIS -->|"encode_text"| EMB
    DIS -->|"validate_mcq, detect_duplicate_options"| VAL
```

---

## 6. Presentation Layer

Implemented in `app.py` and `ui/`:
- **Entry Point (`app.py`):** Configures wide dark layout, injects custom CSS (`inject_custom_css()`), initializes session state (`init_session_state()`), renders the sidebar radio navigation across all 6 pages (`Home`, `Upload Source`, `MCQ Workspace`, `Verification Results`, `Analytics & Export`, `About`), displays active source status, and renders the workflow stepper.
- **Landing & About (`ui/home.py`):** `render_home()` and `render_about()` provide product overview and workflow guidance.
- **Source Upload (`ui/upload.py`):** `render_upload()` accepts `.pdf` uploads (up to 10 MB via `.streamlit/config.toml` and `MAX_UPLOAD_MB = 10`) or pasted text, delegating to `process_pdf_source()` and `process_pasted_source()` in `ui/components.py`.
- **MCQ Workspace (`ui/workspace.py`):** `render_workspace()` supports single-MCQ entry (with sample prefill and clear helpers) and JSON batch upload/processing (`_process_batch_records()`), delegating to `run_mcq_verification()`.
- **Verification Results (`ui/results.py`):** `render_results()` and `render_single_result()` display grounding status badges, retrieval score, retrieved evidence passages, distractor score bars, flags, and recommendations.
- **Analytics & Exports (`ui/analytics.py`):** `render_analytics()` computes quiz-level KPIs and provides JSON (`_to_json_safe`) and CSV (`sanitize_csv_cell`) downloads.
- **Adapter & Preview Layer (`ui/components.py`):** Wraps backend imports in `try ... except (NotImplementedError, ModuleNotFoundError, ImportError)` blocks with a preview/lexical fallback when core modules are unavailable, and displays user-facing `ValueError` messages on invalid inputs.

---

## 7. Document Intelligence Layer

Implemented by Member 2 in `core/`:
- **`core/document.py`:**
  - `extract_pdf(pdf_bytes)`: Uses `pdfplumber` to extract 1-based physical page records `{"page": int, "text": str}` while preserving blank pages and exact text. Enforces `MAX_PDF_BYTES = 10 MB` and `MAX_PDF_PAGES = 50`, rejecting empty, scanned/image-only, corrupted, or password-protected PDFs.
  - `process_text(text)`: Converts raw pasted text into a page-structured record without mutating whitespace or newlines.
- **`core/chunker.py`:**
  - `create_chunks(pages, size=120, overlap=30)`: Splits each page independently into overlapping 120-word chunks (stride 90) so chunks never cross page boundaries and `page["text"][char_start:char_end] == chunk["text"]`.
- **`core/embeddings.py`:**
  - `get_embedding_model()`: Loads and caches `sentence-transformers/all-MiniLM-L6-v2` on `device="cpu"` with `@lru_cache(maxsize=1)`.
  - `encode_text(texts)`: Validates non-empty string sequences and returns L2-normalized NumPy embeddings (`batch_size=32`).
- **`core/retrieval.py`:**
  - `build_document_index(pages)`: Chunks pages, runs `_apply_token_limit_preflight()` (splitting any chunk exceeding `model.max_seq_length` while preserving exact offsets), encodes chunks once, and returns `{"pages", "chunks", "embeddings"}`.
  - `retrieve_evidence(query, document_index, top_k=3)`: Encodes the query, computes cosine similarity against indexed chunk embeddings, filters heavily overlapping same-page chunks (`> 0.5` overlap), and returns top-$k$ `Evidence` dictionaries with `similarity`.

---

## 8. AI Verification Layer

Implemented by Member 3 in `core/`:
- **Input Validation & Duplicate Detection (`core/validation.py`):**
  - `validate_mcq(mcq)` enforces 4-option schema, non-empty `question_id` and `question`, non-boolean `0..3` `correct_index`, input-length limits, and aligned `option_claims` (empty strings `""` permitted as unknown).
  - `normalize_option(text)` applies Unicode NFKC and whitespace normalization while preserving letter case.
  - `detect_duplicate_options(mcq)` checks all 6 option pairs, separating exact duplicates (`duplicate_option`) from case-only differences (`case_only_duplicate`).
- **Factual Grounding & Ambiguity (`core/grounding.py`):**
  - `baseline_grounding(mcq, document_index, top_k=3)`: Rejects `None` or preview indexes (`is_mock=True` or `embeddings=None`), queries `retrieve_evidence(f"{question} {marked_answer}", ...)`, preserves source metadata, and always returns `grounding_status="needs_review"` and `needs_review=True`.
  - `verify_grounding(mcq, evidence)`: Evaluates declarative `option_claims` against exact passages using cached CPU `cross-encoder/nli-deberta-v3-small`, inspecting `model.config.id2label` dynamically and applying softmax only to raw logits (`threshold=0.80`).
  - `detect_ambiguity(mcq, evidence, ...)`: Iterates over all 4 options (reusing `marked_grounding` and optionally retrieving per-option evidence), flagging `supported_distractor`, `multiple_supported_options` ($\ge 2$ supported), and `ambiguity_not_fully_evaluated`.
- **Distractor Scoring (`core/distractor.py`):**
  - `analyze_distractors(mcq, evidence)`: Batch-encodes question, marked answer, 4 options, and source context via `encode_text` (with TF-IDF fallback on `(NotImplementedError, RuntimeError, OSError, ValueError)` or malformed/non-finite vectors), computes weighted scores (`0.30` relevance, `0.30` similarity_quality around target `0.65`, `0.15` length_parity, `0.15` structural_parity, `0.10` uniqueness), and applies critical overrides (`duplicate`, `potentially_ambiguous`).
- **Recommendations & Coordinator (`core/recommendations.py`, `core/verification.py`):**
  - `generate_recommendations(flags, distractors=None)` maps flags to deduplicated, option-indexed guidance.
  - `verify_mcq(mcq, document_index)` orchestrates the pipeline, preserves retrieval failure statuses, and returns the 11-field contract plus `grounding_details`, `ambiguity_details`, `is_mock`, and `degraded_mode`.

> **Separation Principle:** `retrieve_evidence` measures topical similarity (`all-MiniLM-L6-v2`) to find candidate passages; `verify_grounding` measures logical entailment/contradiction (`nli-deberta-v3-small`) over explicit `option_claims`. High retrieval similarity never produces `"supported"` without NLI entailment.

---

## 9. Technology Stack

| Technology | Architectural Layer | Purpose | Selection Rationale | Trade-offs |
| :--- | :--- | :--- | :--- | :--- |
| **Python (3.11+ / 3.14.2)** | All Layers | Core runtime and NLP/UI ecosystem | Unified language across UI, PDF parsing, ML inference, and tests | Single-process GIL limits concurrent multi-user throughput |
| **Streamlit** | Presentation | Multi-page web UI, session state, file upload, charts | Rapid Python-native UI without separate JS/REST server | Re-runs script on interaction; suited for local/small-team use |
| **pdfplumber** | Document Intelligence | Page-aware PDF text extraction | Preserves page boundaries and layout text cleanly | No OCR for scanned/image-only PDFs |
| **sentence-transformers** | Document Intelligence & AI Verification | `all-MiniLM-L6-v2` embeddings and `CrossEncoder` NLI | Local CPU execution, standardized Hugging Face integration | Initial model downloads require internet; CPU latency on large batches |
| **scikit-learn & NumPy** | Document Intelligence & AI Verification | Cosine similarity, array validation, TF-IDF fallback | Fast, deterministic vector math and zero-download lexical fallback | In-memory similarity does not scale to millions of chunks |
| **pandas** | Presentation | Tabular analytics and CSV export generation | Native integration with Streamlit dataframes | Extra memory overhead for very large batches |
| **pytest** | Quality Assurance | Automated unit, contract, and smoke testing | Simple fixture/mocking model (`unittest.mock.patch`) | Real-model smoke tests are slower on CPU (~75–150 s full suite) |

**Why Python + Streamlit instead of separate frontend/backend servers?** For a 3-member hackathon team, eliminating HTTP serialization, CORS, API routing, and a separate JavaScript build toolchain removes integration friction while keeping all backend logic cleanly decoupled in `core/` so a REST layer could still be added later if needed.

---

## 10. End-to-End System Data Flow

```mermaid
sequenceDiagram
    actor User as Educator / Student
    participant UI as Streamlit UI (ui/)
    participant Doc as core/document.py & chunker.py
    participant Emb as core/embeddings.py
    participant Ret as core/retrieval.py
    participant Ver as core/verification.py
    participant Grd as core/grounding.py
    participant Dis as core/distractor.py

    User->>UI: Upload PDF or Paste Text
    UI->>Doc: extract_pdf(bytes) / process_text(str)
    Doc-->>UI: pages [{"page", "text"}, ...]
    UI->>Ret: build_document_index(pages)
    Ret->>Doc: create_chunks(pages)
    Ret->>Emb: encode_text(chunk_texts)
    Emb-->>Ret: L2-normalized embeddings
    Ret-->>UI: document_index {"pages", "chunks", "embeddings"}

    User->>UI: Submit MCQ (+ optional option_claims)
    UI->>Ver: verify_mcq(mcq, document_index)
    Ver->>Ver: validate_mcq() & detect_duplicate_options()
    Ver->>Grd: baseline_grounding(mcq, document_index)
    Grd->>Ret: retrieve_evidence(query, document_index, top_k=3)
    Ret-->>Grd: top-3 Evidence dicts
    Grd-->>Ver: baseline_result
    Ver->>Grd: verify_grounding(mcq, evidence)
    Ver->>Grd: detect_ambiguity(mcq, evidence, document_index, marked_grounding)
    Ver->>Dis: analyze_distractors(mcq, evidence, supported_option_indices)
    Dis->>Emb: encode_text(batch_texts)
    Ver-->>UI: VerificationResult (11 core fields + diagnostics)
    UI-->>User: Render Grounding, Evidence, Distractors & Exports
```

---

## 11. AI Model Architecture

| Role | Exact Model Identifier | Device & Caching | Token Limit | Output Format & Handling |
| :--- | :--- | :--- | :--- | :--- |
| **Bi-Encoder (Retrieval & Distractors)** | `sentence-transformers/all-MiniLM-L6-v2` | `device="cpu"`, `@lru_cache(maxsize=1)` in `core/embeddings.py` | Enforced via `model.max_seq_length` in `core/retrieval.py` | 384-dim L2-normalized float vectors (`normalize_embeddings=True`) |
| **CrossEncoder (Factual NLI)** | `cross-encoder/nli-deberta-v3-small` | `device="cpu"`, `@lru_cache(maxsize=1)` in `core/grounding.py` | `512` tokens (`max_seq_length = 512`) | Raw logits (`Identity` activation) with `id2label = {0: 'contradiction', 1: 'entailment', 2: 'neutral'}`; softmax applied only to unnormalized logits |

- **Initial Downloads vs. Runtime:** Both models download from Hugging Face Hub on first invocation and load from local cache afterward.
- **Model Limitations:** NLI softmax outputs are uncalibrated scores (not correctness probabilities); DeBERTa NLI truncates beyond 512 tokens, requires explicit declarative `option_claims`, and can be brittle on multi-step numeric, negated, or code-output reasoning (mitigated via `complex_reasoning_caution` + `needs_review=True`).
- **Degraded / Fallback Modes:**
  - If `encode_text` raises `(NotImplementedError, RuntimeError, OSError, ValueError)` or returns malformed/non-finite vectors, `core/distractor.py` falls back to `TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))` and sets `degraded_mode=True` + `"tfidf_degraded_mode"`.
  - If `get_nli_model()` or `model.predict()` fails, `core/grounding.py` returns `grounding_status="needs_review"`, `needs_review=True`, and `"nli_unavailable"`.

---

## 12. Data Architecture

QuizGuard AI uses **pure in-memory Python data structures**—there is **no SQL database, NoSQL store, or external vector database**.

1. **Source Pages (`list[dict]`):** `[{"page": 1, "text": "..."}]` (1-based `int` for PDFs; `"Pasted Text - Section N"` in UI preview or `1` in `core/document.py::process_text`).
2. **Chunks (`list[dict]`):** `{"chunk_id": "chunk_1", "page": 1, "char_start": 0, "char_end": 142, "text": "..."}`.
3. **Document Index (`dict`):** `{"pages": [...], "chunks": [...], "embeddings": np.ndarray}` (plus optional `"document_name"`, `"source_type"`, `"total_pages"`, `"is_mock"`).
4. **MCQ Dictionary (`dict`):** `{"question_id", "question", "options" (4 strings), "correct_index" (0..3), optional "option_claims" (4 strings)}`.
5. **Evidence Record (`dict`):** `{"chunk_id", "page", "char_start", "char_end", "text", "similarity"}`.
6. **Verification Report (`dict`):** 11 required JSON-serializable fields (`question_id`, `question`, `correct_answer`, `grounding_status`, `retrieval_score`, `evidence`, `distractors`, `distractor_quality`, `flags`, `recommendations`, `needs_review`) plus optional `is_mock`, `degraded_mode`, `grounding_details`, and `ambiguity_details`.

---

## 13. State Management and Caching

- **Globally Cached Resources (Process-Wide):**
  - `core/embeddings.py::get_embedding_model()` and `core/grounding.py::get_nli_model()` use `@lru_cache(maxsize=1)` so model weights are loaded once per Python process and shared across requests.
- **Session-Specific User Data (`st.session_state`):**
  - Each Streamlit browser session stores its own `document_index`, `source_summary`, `source_name`, `results`, `current_page`, and form inputs via `init_session_state()` in `ui/components.py`.
  - Document indexes are built once on upload/paste and reused across all single and batch MCQ verifications in that session.
  - Because `document_index` lives in `st.session_state`, user documents and verification results remain isolated per Streamlit session and are discarded when the session ends.

---

## 14. Integration Architecture

All inter-module communication occurs via synchronous Python function calls and plain dictionaries:

- **Member 1 (`ui/`) $\leftrightarrow$ Member 2 (`core/document.py`, `core/retrieval.py`):**
  - `process_pdf_source` / `process_pasted_source` call `extract_pdf` / `process_text` and `build_document_index(pages)`.
- **Member 1 (`ui/`) $\leftrightarrow$ Member 3 (`core/verification.py`):**
  - `run_mcq_verification` calls `verify_mcq(mcq, document_index)`.
- **Member 3 (`core/`) $\leftrightarrow$ Member 2 (`core/retrieval.py`, `core/embeddings.py`):**
  - `core/grounding.py` calls `core.retrieval.retrieve_evidence(query, document_index, top_k=3)` in both `baseline_grounding` and `detect_ambiguity`.
  - `core/distractor.py` calls `core.embeddings.encode_text(texts)` in `_encode_batch`.

---

## 15. Error Handling and Fault Tolerance

```mermaid
flowchart TD
    Start["verify_mcq(mcq, document_index)"] --> Val{"validate_mcq(mcq)"}
    Val -- "ValueError" --> OutInv["Return needs_review=True + invalid_mcq_schema"]
    Val -- "Valid" --> Base["baseline_grounding(mcq, document_index)"]
    Base --> Blocked{"Missing / Preview Index or Retrieval Error?"}
    Blocked -- "Yes (is_mock / embeddings=None / Exception)" --> Keep["Preserve needs_review=True & retrieval error flags (Skip NLI)"]
    Blocked -- "No (Evidence Retrieved)" --> NLI{"verify_grounding & detect_ambiguity"}
    NLI -- "Missing option_claims or NLI Exception" --> FallbackNLI["Fallback to needs_review=True (missing_option_claim / nli_unavailable)"]
    NLI -- "NLI Succeeded" --> NLIRes["supported / contradicted / needs_review / insufficient_evidence"]
    Keep --> Dis["analyze_distractors(mcq, evidence)"]
    FallbackNLI --> Dis
    NLIRes --> Dis
    Dis --> EmbOK{"encode_text Valid & Finite?"}
    EmbOK -- "Yes" --> Score["Weighted Score + Overrides (MiniLM)"]
    EmbOK -- "No (RuntimeError / NaN / Stub)" --> TFIDF["TF-IDF Fallback (degraded_mode=True)"]
    Score --> Final["generate_recommendations() -> VerificationResult"]
    TFIDF --> Final
```

- **Invalid Documents:** Rejected with `ValueError` in `core/document.py` (empty, $>10\text{ MB}$, $>50\text{ pages}$, scanned, password-protected).
- **Preview / Unindexed Sources:** `baseline_grounding()` detects `is_mock=True` or `embeddings=None` and blocks NLI/retrieval with `"preview_document_index"`.
- **Retrieval / Model Failures:** Never silently converted into `"insufficient_evidence"`; `verify_mcq` preserves `"retrieval_unavailable"`, `"retrieval_failed"`, or `"nli_unavailable"` with `needs_review=True`.

---

## 16. Security and Privacy Architecture

- **Local Processing:** Uploaded PDFs and pasted text are processed in memory within the local Python process; `.streamlit/config.toml` sets `gatherUsageStats = false`.
- **Upload & Input Validation:** `.streamlit/config.toml` caps uploads at `10 MB`; `core/document.py` independently validates `%PDF-` / byte size / page count; `core/validation.py` enforces string types and character-length caps.
- **CSV Export Hardening:** `ui/components.py::sanitize_csv_cell()` mitigates spreadsheet formula injection on exported CSV cells.
- **HTML Escaping:** `app.py` escapes `source_name` with `html.escape()` before rendering inside HTML cards.
- **Repository Hygiene:** `.gitignore` excludes `.venv/`, caches, and local artifacts; no credentials or private documents are stored in the repository.
- **Scope Caveat:** QuizGuard AI has no authentication, role-based access control, encryption at rest, or multi-tenant isolation because it is designed as a single-user/local-session application.

---

## 17. Performance and Scalability

- **Model Reuse:** `@lru_cache(maxsize=1)` avoids reloading MiniLM and DeBERTa weights per question.
- **Batch Encoding:** `build_document_index` encodes all chunks in batches (`batch_size=32`); `analyze_distractors` batch-encodes `[question, correct_answer, *options, context]` in one `encode_text` call.
- **CPU Bottlenecks:** On CPU, initial NLI load took `75.59 s` (including offline HF Hub retries) and warm NLI + distractor verification averaged `273.19 ms` per MCQ (`348.57 ms` max) in our 40-item evaluation. Running per-option NLI across 4 options multiplies NLI pairs when `option_claims` are provided.
- **Memory & Document Limits:** `MAX_PDF_PAGES = 50` and `MAX_PDF_BYTES = 10 MB` keep in-memory chunk counts and `(N, 384)` embedding matrices small for local laptops.
- **Prototype vs. Future Scaling:** Current synchronous single-process execution is suitable for single quizzes and small JSON batches, not concurrent multi-user web traffic or large textbook corpora.

---

## 18. Deployment Architecture

**Verified Deployment Model (Local Execution):**  
No `Dockerfile`, `Procfile`, or cloud CI/CD manifests exist in the repository. The verified execution model is a local Python virtual environment running Streamlit:

```mermaid
flowchart TB
    Dev["Local Machine (Windows / macOS / Linux)"]
    Venv["Python Virtual Environment (.venv)"]
    ST["Streamlit Server (python -m streamlit run app.py, localhost:8501)"]
    Core["core/ Document & Verification Engines (CPU)"]
    Cache["Local Hugging Face Model Cache"]
    Browser["User Web Browser (http://localhost:8501)"]

    Dev --> Venv
    Venv --> ST
    ST --> Core
    Core <--> Cache
    Browser <-->|"HTTP / WebSocket"| ST
```

- **Possible Future Cloud Deployment (Proposed, Not Implemented):** Containerized single-node deployment (e.g., Docker + Streamlit Community Cloud or Cloud Run with persistent model cache and pinned `requirements.txt`).

---

## 19. Architectural Decisions and Trade-offs

| Decision | Benefit | Limitation / Trade-off | Alternative Considered |
| :--- | :--- | :--- | :--- |
| **Modular Monolith over Microservices** | Zero network latency, simple local setup, fast hackathon iteration | Cannot independently scale UI and ML inference processes | FastAPI backend + React frontend |
| **Python-Only Stack (Streamlit)** | Rapid UI development with direct access to NumPy/pandas/ML objects | Less granular UI state control than a SPA | React / Next.js frontend |
| **In-Memory Cosine Search over Vector DB** | Zero external services; sub-millisecond search for $\le 50$ pages | Index is ephemeral per session; unsuitable for huge corpora | FAISS / Chroma / Qdrant |
| **Pretrained MiniLM + DeBERTa NLI over Custom Training** | Works zero-shot on educational text without training data | Uncalibrated scores; 512-token limit; weaker on code/math | Fine-tuned domain NLI or external LLM API |
| **Conservative `needs_review` over Auto-Correction** | Never corrupts educator answer keys; transparent uncertainty | Requires human review when `option_claims` are missing or complex | Auto-rewriting `correct_index` |

---

## 20. High-Level Testing Strategy

- **Setup & Contract Smoke Tests (`tests/test_setup.py`):** Verifies required files, `app.py` AST syntax, UI imports, core callable contracts, and `sample_mcqs.json` / `benchmark.json` schemas without loading heavy models.
- **Document & Retrieval Tests (`tests/test_document.py`, `tests/test_chunker.py`, `tests/test_retrieval.py`):** Verify PDF/text limits, exact character-offset preservation, token-limit splitting, and cosine retrieval.
- **Verification Unit & Integration Tests (`tests/test_distractor.py`, `tests/test_grounding.py`, `tests/test_verification.py`):**
  - Deterministic mocked tests for validation, 6-pair duplicates, boundary scores (`49.99`, `50.0`, `74.99`, `75.0`), critical overrides, NLI `id2label`/logit handling, retrieval/model failures, preview indexes, and JSON serializability.
  - Real-model smoke tests for MiniLM embeddings, `build_document_index`/`retrieve_evidence`, and `cross-encoder/nli-deberta-v3-small`.
- **AI Benchmark Evaluation (`sample_data/benchmark.json`):** 40 Class 11 CS candidate MCQs (`tuning` and `held_out` splits, `pending_human_review`) for measuring grounding accuracy and weak-distractor precision/recall once human review is completed.

---

## 21. Current Limitations

1. **Frontend–Backend Alignment Gaps (`ui/components.py`):**
   - `readable_pages = len(index.get("pages", []))` counts blank pages preserved by `core/document.py::extract_pdf()`.
   - `validate_mcq_dict()` coerces inputs with `str(...)` rather than delegating directly to `core/validation.py::validate_mcq()`.
   - `ui/results.py` does not yet surface all `grounding_details` and `ambiguity_details` fields returned by `verify_mcq()`.
2. **Unpinned Dependencies:** `requirements.txt` does not pin exact package versions across team laptops.
3. **Unvalidated Benchmark Labels:** `sample_data/benchmark.json` labels remain `pending_human_review`, and `Recall@3` / live-MiniLM distractor precision have not yet been measured end-to-end.
4. **No OCR or Automated Claim Generation:** Scanned PDFs are rejected, and NLI requires manually supplied `option_claims` (falling back to `needs_review` otherwise).

---

## 22. Future Architecture

*The following enhancements are proposed for future iterations and are not currently implemented:*
- **Controlled Claim Generation:** Convert `(question, option)` pairs into declarative `option_claims` automatically when omitted, while clearly tagging generated claims.
- **Persistent Index Storage & Batch Workers:** Cache document indexes in SQLite/disk or a lightweight vector store with background job queues for large institutional quiz banks.
- **OCR & Multimodal PDF Support:** Optional Tesseract/OCR pipeline for scanned textbooks and diagram-heavy pages.
- **LMS Integration & Multilingual Support:** LTI/QTI export connectors for Moodle/Canvas and multilingual NLI/embedding models.

---

## 23. Conclusion

QuizGuard AI demonstrates a clean, modular, local-first architecture for educational assessment verification. By uniting `pdfplumber` page-aware ingestion, cached `all-MiniLM-L6-v2` semantic retrieval, `cross-encoder/nli-deberta-v3-small` factual NLI, and 5-component distractor scoring inside a single Python/Streamlit monolith, the system delivers transparent, reproducible, human-in-the-loop quality assurance without external AI API dependencies.
