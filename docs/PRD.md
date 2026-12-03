# QuizGuard AI — Product Requirements Document (PRD)

**Source-Grounded MCQ & Distractor Verifier**  
*Every question backed by evidence. Every option built for learning.*

---

## Table of Contents

- [1. Document Information](#1-document-information)
- [2. Executive Summary](#2-executive-summary)
- [3. Problem Statement](#3-problem-statement)
- [4. Product Vision and Mission](#4-product-vision-and-mission)
- [5. Goals and Objectives](#5-goals-and-objectives)
- [6. Target Users and Personas](#6-target-users-and-personas)
- [7. Value Proposition and USP](#7-value-proposition-and-usp)
- [8. Product Scope](#8-product-scope)
- [9. User Stories](#9-user-stories)
- [10. Functional Requirements](#10-functional-requirements)
- [11. Non-Functional Requirements](#11-non-functional-requirements)
- [12. User Journey](#12-user-journey)
- [13. Product Features](#13-product-features)
- [14. AI and NLP Overview](#14-ai-and-nlp-overview)
- [15. Feature Prioritization](#15-feature-prioritization)
- [16. Success Metrics](#16-success-metrics)
- [17. MVP Acceptance Criteria](#17-mvp-acceptance-criteria)
- [18. Risks and Mitigation Strategies](#18-risks-and-mitigation-strategies)
- [19. Team Responsibilities](#19-team-responsibilities)
- [20. Product Roadmap and Future Scope](#20-product-roadmap-and-future-scope)
- [21. Conclusion](#21-conclusion)

---

## 1. Document Information

| Field | Details |
| :--- | :--- |
| **Product Name** | QuizGuard AI — Source-Grounded MCQ & Distractor Verifier |
| **Version** | 2.0 (Repository-Aligned Technical PRD) |
| **Hackathon & Problem Statement** | NextGen Hack 2026 — Problem Statement 08 (PS-08) |
| **Domain** | AI for Education |
| **Document Status** | Draft for Hackathon Evaluation & Team Integration |
| **Technology Stack** | Python (3.11 recommended; verified on 3.14.2), Streamlit, `pdfplumber`, `sentence-transformers`, `scikit-learn`, `NumPy`, `pandas`, `pytest` |
| **Team Structure** | 3-Member Engineering Team: Member 1 (Streamlit Application Engineer), Member 2 (Document Intelligence Engineer), Member 3 (AI Verification Engineer) |

> **Documentation Scope Note:** The external *QuizGuard AI PRD v1.0 PDF* and *Team Development Workflow* files were not present in this repository. All requirements, statuses, and metrics in this document are derived directly from the repository source code, `README.md`, `docs/architecture.md`, `docs/data_contract.md`, `sample_data/`, and observed test runs.

---

## 2. Executive Summary

Multiple-choice questions (MCQs) are a cornerstone of classroom quizzes, competitive exams, and self-paced e-learning. While generative AI tools can draft MCQs in seconds, they frequently introduce **hallucinated facts**, **unsupported or contradicted answer keys**, **ambiguous stems where multiple options are defensible**, **duplicate choices**, and **implausible distractors** that let test-takers guess without mastering the material.

**QuizGuard AI** solves this as a **source-grounded verification layer** rather than another quiz generator. Educators and learners upload an authoritative PDF (up to 10 MB / 50 pages) or paste reference text, submit single MCQs or JSON batches, and receive:

1. **Traceable Source Evidence:** Exact retrieved passages with physical page numbers and inclusive/exclusive character offsets (`char_start`, `char_end`).
2. **NLI-Based Factual Grounding:** Natural Language Inference (`cross-encoder/nli-deberta-v3-small`) over declarative `option_claims` to distinguish topical similarity from factual entailment or contradiction, with a conservative retrieval-only fallback (`needs_review`) when claims or models are unavailable.
3. **Multi-Answer Ambiguity Detection:** Per-option NLI checks across all four options to flag non-marked options that are also factually supported.
4. **Explainable Distractor Quality Scoring:** A weighted 0–100 heuristic score combining semantic relevance, moderate answer-relatedness, length parity, structural parity, and uniqueness, plus critical overrides for duplicates and potentially ambiguous options.
5. **Actionable Recommendations & Exports:** Deduplicated, option-indexed revision guidance and sanitized JSON/CSV report exports.

---

## 3. Problem Statement

Auto-generated and hastily authored educational assessments suffer from eight recurring quality failures:

1. **AI-Generated Quiz Hallucinations:** LLMs fabricate dates, definitions, APIs, or properties that do not appear in the assigned textbook or lecture notes.
2. **Unsupported Correct Answers:** A marked answer may be generally true or topically related, yet lacks backing in the provided course material.
3. **Contradictory Answers:** The designated correct option directly contradicts the source text (e.g., marking `"Lists are immutable"` when the text states `"Lists are mutable"`).
4. **Weak Distractors:** Off-topic or absurd incorrect options (e.g., `"Elephant"` in a Python data-types question) allow students to eliminate choices without domain knowledge.
5. **Duplicate Options:** Repeated or near-identical options—including Unicode/whitespace variants or case-only variants—waste an option slot or confuse learners.
6. **Multiple Potentially Correct Answers:** Poorly scoped stems allow more than one option to be factually valid under the source text (e.g., asking `"Which Python data type is immutable?"` with both `"Tuple"` and `"String"` as choices).
7. **Lack of Source Traceability:** Traditional tools do not link a question back to the exact page and character span where the concept is taught.
8. **Manual Verification Challenges:** Reviewing dozens of AI-generated MCQs line-by-line against a 30-page PDF is slow, error-prone, and inconsistent across reviewers.

### Representative MCQ Example

```json
{
  "question_id": "q001",
  "question": "Which Python data type is immutable?",
  "options": ["List", "Tuple", "Dictionary", "Elephant"],
  "correct_index": 1
}
```

- **Why this example matters:** The marked answer `"Tuple"` (`correct_index: 1`) is supported by *"Tuples are immutable sequences in Python."*, and `"List"` / `"Dictionary"` are plausible domain distractors, but `"Elephant"` is an unrelated weak distractor that degrades assessment quality.
- **Ambiguity variant:** If `"Elephant"` is replaced with `"String"` alongside the passage *"Tuples and strings are immutable; lists and dictionaries are mutable."*, the stem becomes ambiguous because two options are factually supported.

---

## 4. Product Vision and Mission

- **Vision:** Make every AI-assisted and educator-authored assessment verifiably grounded in authoritative learning material, eliminating hallucinations and low-effort guesswork from digital education.
- **Mission:** Provide a transparent, local-first, human-in-the-loop verification engine that pairs dense semantic retrieval with Natural Language Inference and explainable distractor diagnostics—keeping educators in full control of the final answer key.

---

## 5. Goals and Objectives

### Primary Objectives
1. **Verify Factual Grounding Without Conflating Similarity with Truth:** Distinguish topical relevance (cosine similarity) from logical entailment and contradiction using NLI, defaulting to `needs_review` whenever evidence or claims are insufficient.
2. **Preserve Full Source Traceability:** Return exact `chunk_id`, `page`, `char_start`, and `char_end` offsets for every retrieved passage.
3. **Quantify Distractor Quality Explainably:** Score every distractor across relevance, answer-relatedness, length parity, structural parity, and uniqueness, surfacing clear flags and recommendations.
4. **Detect Ambiguity & Duplicates:** Identify multiple supported answers and all-pair exact/case-only duplicates across all four options.

### Secondary Objectives
1. **Local-First, Offline-Capable Execution:** Run CPU-based MiniLM embeddings and DeBERTa NLI inference locally without external paid AI APIs or external vector databases.
2. **Batch Workflow & Analytics:** Support JSON batch verification, summary KPIs, and sanitized CSV/JSON exports for educators.
3. **Strict Modular Contracts:** Maintain clean separation between UI (`ui/`), document intelligence (`core/document.py`, `chunker.py`, `embeddings.py`, `retrieval.py`), and verification (`core/validation.py`, `grounding.py`, `distractor.py`, `recommendations.py`, `verification.py`).

---

## 6. Target Users and Personas

| Persona | Profile | Core Needs | Key Pain Points |
| :--- | :--- | :--- | :--- |
| **School & High-School Teachers** | Authoring weekly quizzes from NCERT/textbook PDFs (e.g., Class 11 CS) | Fast check that every answer matches the textbook | AI tools invent facts outside the syllabus; weak distractors make tests too easy |
| **University Professors & TAs** | Building midterms and lab assessments from lecture slides | Catch subtle contradictions, ambiguous stems, and code-syntax casing bugs | Manual cross-checking against 40+ slide pages is time-consuming |
| **Students & Self-Learners** | Reviewing practice MCQs generated from study notes | Confidence that practice keys are accurate and linked to exact pages | Studying from hallucinated answer keys reinforces misconceptions |
| **Educational Content Creators** | Publishing question banks for MOOCs and textbooks | Consistent option formatting, parity, and uniqueness at scale | Inconsistent option lengths and accidental duplicate choices slip past review |
| **Coaching Institutes** | Preparing high-stakes competitive exam mock tests | Zero-ambiguity questions where only one option is defensible | Student challenges over multiple-correct-answer questions |
| **EdTech Platforms** | Integrating automated QA into content pipelines | Deterministic JSON contracts, machine-readable flags, and auditability | Black-box LLM-as-a-judge scores lack page-level evidence and reproducibility |

---

## 7. Value Proposition and USP

Unlike traditional AI quiz generators that optimize for fluent text generation—or LLM-as-a-judge wrappers that provide opaque pass/fail verdicts—**QuizGuard AI** offers:

1. **Verification-First Architecture:** Built specifically to audit existing MCQs against user-supplied ground-truth sources rather than generating unverified questions.
2. **Explicit Separation of Relatedness vs. Truth:** Uses `all-MiniLM-L6-v2` for retrieval and distractor topicality, and `cross-encoder/nli-deberta-v3-small` for entailment/contradiction, never treating high cosine similarity as proof of factual correctness.
3. **Conservative Human-in-the-Loop Design:** Never silently overwrites the educator's `correct_index`; flags missing claims, conflicting passages, complex reasoning, and degraded modes as `needs_review=True`.
4. **Deterministic, Explainable Diagnostics:** Exposes raw cosine similarities, per-component distractor scores, per-option NLI predictions, and rule-based recommendations in a strict JSON contract.
5. **Zero External AI API Lock-In:** Runs locally on CPU with open-weight Hugging Face models and `pdfplumber`.

---

## 8. Product Scope

### Implemented Functionality (Verified in Repository)
- **Document & Text Ingestion (`core/document.py`, `core/chunker.py`):** Page-aware `pdfplumber` extraction (1–10 MB, max 50 pages, rejecting empty/scanned/password-protected PDFs), raw text ingestion (`process_text`), and overlapping 120-word/30-overlap chunking preserving exact `page`, `char_start`, and `char_end`.
- **Embedding & Retrieval Engine (`core/embeddings.py`, `core/retrieval.py`):** Cached CPU `sentence-transformers/all-MiniLM-L6-v2` encoder (`encode_text`), token-limit-aware chunk splitting, L2-normalized cosine similarity top-$k$ retrieval (`build_document_index`, `retrieve_evidence`), and overlap filtering.
- **MCQ Validation & Duplicate Detection (`core/validation.py`):** Strict 4-option validation (`validate_mcq`), NFKC/whitespace normalization preserving case (`normalize_option`), and 6-pair duplicate/case-only detection (`detect_duplicate_options`).
- **NLI Grounding & Multi-Answer Ambiguity (`core/grounding.py`):** Retrieval-only fallback (`baseline_grounding`), cached CPU `cross-encoder/nli-deberta-v3-small` inference (`get_nli_model`, `verify_grounding`) with dynamic `id2label` inspection and logit-only softmax, plus per-option ambiguity detection (`detect_ambiguity`).
- **Weighted Distractor Scoring (`core/distractor.py`):** 5-component scoring (`relevance` 0.30, `similarity_quality` 0.30, `length_parity` 0.15, `structural_parity` 0.15, `uniqueness` 0.10) with TF-IDF fallback on model failure and critical overrides (`duplicate`, `potentially_ambiguous`).
- **Recommendations & Coordinator (`core/recommendations.py`, `core/verification.py`):** Deduplicated, option-indexed recommendations and 11-field `verify_mcq` output with `grounding_details` and `ambiguity_details`.
- **Streamlit UI (`app.py`, `ui/`):** 6-page navigation (`Home`, `Upload Source`, `MCQ Workspace`, `Verification Results`, `Analytics & Export`, `About`), single and JSON batch MCQ entry, KPI cards, and sanitized CSV/JSON export.
- **Candidate Benchmark Dataset (`sample_data/benchmark.json`):** 40 Class 11 Computer Science candidate MCQs across 5 categories, marked `pending_human_review`.

### MVP Scope
- End-to-end local verification of pasted text and selectable-text PDFs (up to 10 MB / 50 pages) for 4-option MCQs with zero-based `correct_index`.
- Clear display of grounding status, top-3 evidence passages with page/character spans, 3 distractor quality reports, flags, and recommendations, plus JSON/CSV export.

### Partially Implemented Functionality
- **Frontend–Backend Integration Hardening (`ui/components.py`):** While `app.py` and all `ui/` pages exist, `ui/components.py` adapters require alignment with backend `validate_mcq`, protected import error boundaries, blank-page filtering for readable PDF page counts, and UI rendering of `grounding_details` / `ambiguity_details`.
- **Benchmark Evaluation & Threshold Calibration:** `sample_data/benchmark.json` contains 40 candidate MCQs, but human label review is pending and provisional thresholds (`0.25`, `0.65`, `0.80`, `0.92`) are not yet calibrated on validated ground truth.
- **Dependency Pinning:** `requirements.txt` lists all 7 packages without pinned versions.

### Future Scope
- Automated declarative `option_claims` generation from question + option stems using a controlled linguistic/transformer template.
- OCR support for scanned PDFs and multi-document cross-referencing.
- Calibrated NLI confidence thresholds and domain-specific distractor tuning.

### Out-of-Scope Functionality
- Automated MCQ generation from scratch.
- External paid LLM APIs (e.g., OpenAI, Gemini API), external vector databases, or separate REST/Node/React servers (explicitly prohibited in project architecture).
- Automatic silent modification of the educator's `correct_index`.

---

## 9. User Stories

1. **US-01 (Source Upload):** As an educator, I want to upload a textbook PDF or paste lecture notes, so that my quiz questions are verified strictly against my course material.
   - *Acceptance Criteria:* System accepts `.pdf` ($\le 10$ MB, $\le 50$ pages) or non-empty text, preserves page numbers and character offsets, and reports clear errors for scanned, encrypted, or oversized PDFs.
2. **US-02 (MCQ Validation):** As an educator, I want malformed MCQs to be caught with clear error messages, so that invalid indices or missing options do not produce misleading AI scores.
   - *Acceptance Criteria:* `validate_mcq` rejects non-4-option lists, blank stems/options, boolean or out-of-range `correct_index`, and misaligned `option_claims`, while allowing empty `""` claims to represent unknown statements.
3. **US-03 (Factual Grounding & Traceability):** As a professor, I want to see whether the marked answer is entailed, contradicted, or unsupported by exact source passages, so that I can fix hallucinated keys quickly.
   - *Acceptance Criteria:* `verify_mcq` returns `grounding_status`, `evidence` with `page`, `char_start`, `char_end`, and `similarity`, and flags `needs_review=True` whenever claims are missing, conflicting, or retrieval fails.
4. **US-04 (Ambiguity Detection):** As a test author, I want to be alerted if a distractor is also factually supported by the source text, so that students do not face multiple-correct-answer questions.
   - *Acceptance Criteria:* `detect_ambiguity` evaluates all four options, flags `supported_distractor` / `multiple_supported_options`, overrides supported distractors to `potentially_ambiguous`, and preserves the educator's original `correct_answer`.
5. **US-05 (Distractor & Duplicate Audit):** As a content creator, I want each distractor scored on relevance, relatedness, length parity, structural parity, and uniqueness, so that I can replace off-topic or duplicate choices.
   - *Acceptance Criteria:* `analyze_distractors` returns exactly 3 JSON-serializable reports with 0–100 component scores, weighted `quality_score`, `classification`, `flags`, and `recommendation`.
6. **US-06 (Batch Verification & Export):** As an EdTech reviewer, I want to verify a JSON batch of MCQs and export results as JSON or CSV, so that I can audit and archive quiz quality reports.
   - *Acceptance Criteria:* UI processes valid JSON MCQ arrays, displays aggregate KPIs on the Analytics page, and exports formula-safe CSV and JSON-safe reports.

---

## 10. Functional Requirements

| Req ID | Feature | Description | Priority | Implementation Status | Acceptance Criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FR-01** | PDF Ingestion | Extract text page-by-page from PDF bytes via `pdfplumber` | P0 | Implemented (`core/document.py`) | Enforces 10 MB & 50-page cap; preserves 1-based page numbers and blank pages; rejects scanned/encrypted PDFs |
| **FR-02** | Pasted-Text Ingestion | Convert raw pasted text into page-structured records | P0 | Implemented (`core/document.py`) | Preserves exact input string without mutating whitespace or newlines |
| **FR-03** | Page-Aware Chunking | Split pages into overlapping 120-word chunks (30-word overlap) | P0 | Implemented (`core/chunker.py`) | `page["text"][char_start:char_end] == chunk["text"]`; chunks never cross page boundaries |
| **FR-04** | Semantic Embeddings | Encode passages/queries using cached CPU `all-MiniLM-L6-v2` | P0 | Implemented (`core/embeddings.py`) | Lazy `@lru_cache` loading; L2-normalized `(N, 384)` NumPy vectors; rejects empty inputs |
| **FR-05** | Document Indexing & Retrieval | Split token-oversized chunks, index embeddings, retrieve top-$k$ passages | P0 | Implemented (`core/retrieval.py`) | Returns `Evidence` dicts with `chunk_id`, `page`, `char_start`, `char_end`, `text`, `similarity` |
| **FR-06** | MCQ Input Validation | Validate 4-option schema, `0..3` non-bool `correct_index`, length limits, `option_claims` | P0 | Implemented (`core/validation.py`) | Returns `None` on valid input; raises descriptive `ValueError` on malformed input |
| **FR-07** | Duplicate & Case Detection | Check all 6 option pairs using NFKC + whitespace normalization | P0 | Implemented (`core/validation.py`) | Flags exact duplicates (`duplicate_option`) and case-only diffs (`case_only_duplicate`) preserving original indices |
| **FR-08** | Retrieval Grounding Baseline | Query `retrieve_evidence(q + ans, index, top_k=3)` and flag for review | P0 | Implemented (`core/grounding.py`) | Always returns `needs_review=True` & `grounding_status="needs_review"`; handles preview/missing/failed indexes |
| **FR-09** | NLI Factual Verification | Evaluate declarative `option_claims` against passages via `cross-encoder/nli-deberta-v3-small` | P0 | Implemented (`core/grounding.py`) | Reads `id2label` dynamically; applies softmax only to logits; handles `supported`, `contradicted`, `needs_review`, `insufficient_evidence` |
| **FR-10** | Multi-Answer Ambiguity Detection | Run per-option NLI checks across all 4 options | P1 | Implemented (`core/grounding.py`) | Flags `supported_distractor`, `multiple_supported_options` ($\ge 2$ supported), and `ambiguity_not_fully_evaluated` |
| **FR-11** | Distractor Analysis & Weighted Scoring | Score 3 distractors on 5 weighted components + critical overrides | P0 | Implemented (`core/distractor.py`) | Weights `0.30/0.30/0.15/0.15/0.10`; TF-IDF degraded fallback on model error; outputs JSON-safe dicts |
| **FR-12** | Recommendation Engine | Map diagnostic flags to deduplicated, option-indexed guidance | P1 | Implemented (`core/recommendations.py`) | Preserves order, removes duplicates, includes `option_index`, never invents facts |
| **FR-13** | Verification Coordinator | Orchestrate end-to-end verification into 11-field contract + diagnostics | P0 | Implemented (`core/verification.py`) | Preserves retrieval failures, exposes `grounding_details` & `ambiguity_details`, never alters `correct_answer` |
| **FR-14** | Streamlit UI & Batch Workspace | 6-page dark-theme UI for upload, single/batch MCQs, results, analytics | P0 | Partially Integrated (`app.py`, `ui/`) | Pages exist; frontend adapter error handling, validation alignment, & NLI detail rendering need final alignment |
| **FR-15** | Analytics & Report Export | Aggregate verification KPIs and export JSON/CSV reports | P1 | Implemented in UI (`ui/analytics.py`) | Exports `_to_json_safe` JSON and `sanitize_csv_cell` formula-safe CSV |

---

## 11. Non-Functional Requirements

| Category | Target Requirement | Measured / Observed Status |
| :--- | :--- | :--- |
| **Performance** | Cold model load $< 120$ s on CPU; warm per-MCQ verification $< 1$ s | **Measured (CPU, 40-item NLI benchmark):** Cold NLI load `75.59 s` (incl. offline HF Hub retries); warm mean `273.19 ms` / max `348.57 ms` per MCQ. End-to-end PDF + MiniLM + NLI runtime in Streamlit is not yet benchmarked. |
| **Reliability** | Graceful fallback when models fail to load, retrieval fails, or preview indexes are passed | **Verified in unit tests:** `core/distractor.py` falls back to TF-IDF (`degraded_mode=True`); `core/grounding.py` and `core/verification.py` preserve `needs_review` without crashing. |
| **Usability** | Clear status badges, non-blocking warnings, and actionable recommendations | **Partially verified:** Backend emits structured flags and recommendations; Streamlit `AppTest` end-to-end UI verification is pending. |
| **Privacy** | All PDFs, text, and embeddings remain local in-memory; no external AI API calls | **Verified in code:** `gatherUsageStats = false` in `.streamlit/config.toml`; no external API calls beyond Hugging Face model weight downloads. |
| **Maintainability** | Modular separation across 3 member boundaries and typed contracts | **Verified:** `core/` cleanly split into 9 single-purpose modules with `pytest` suites. |
| **Explainability** | Expose raw cosine similarities, NLI scores, component breakdowns, and offsets | **Verified:** Exposed via `evidence`, `raw_diagnostics`, `component_scores`, `grounding_details`, and `ambiguity_details`. |
| **Resource Consumption** | CPU-only inference using lightweight models (`all-MiniLM-L6-v2`, `nli-deberta-v3-small`) | **Verified:** Both models configured with `device="cpu"` and `@lru_cache(maxsize=1)`. |
| **Portability** | Cross-platform Python (Windows/macOS/Linux) with reproducible dependencies | **Gap:** `requirements.txt` currently lacks pinned package versions; verified locally on Windows with Python 3.14.2. |

---

## 12. User Journey

```mermaid
flowchart TD
    A["1. Upload PDF or Paste Source Text"] --> B{"Valid Live Source?"}
    B -- "Invalid / Scanned / >50 pages" --> C["Display Actionable Ingestion Error"]
    B -- "Valid" --> D["Extract Pages & Create Overlapping Chunks"]
    D --> E["Encode Chunks & Build Vector Index (MiniLM)"]
    E --> F["2. Enter Single MCQ or Upload JSON Batch"]
    F --> G{"validate_mcq()"}
    G -- "Malformed Schema" --> H["Return needs_review + Validation Error"]
    G -- "Valid 4-Option MCQ" --> I["Detect Exact & Case-Only Duplicates"]
    I --> J["Retrieve Top-3 Evidence Passages"]
    J --> K{"option_claims Provided?"}
    K -- "Missing" --> L["Retrieval-Only Baseline (needs_review)"]
    K -- "Provided" --> M["Run NLI Verification & Per-Option Ambiguity"]
    L --> N["Analyze 3 Distractors (Semantic, Parity, Uniqueness)"]
    M --> N
    N --> O["Generate Recommendations & Verification Report"]
    O --> P["3. Review Dashboard, Analytics & Export JSON/CSV"]
```

---

## 13. Product Features

1. **Page-Aware Document & Text Processing:** Extracts selectable PDF text page-by-page (`pdfplumber`) or raw pasted text, splitting into overlapping 120-word chunks that never cross page boundaries and preserve exact `char_start` / `char_end` spans.
2. **Strict Schema & Programming-Safe Duplicate Guard:** Enforces zero-based 4-option MCQs while using Unicode NFKC normalization that preserves letter case so programming options (`True` vs `true`, `list()` vs `List()`) are flagged for review rather than silently collapsed.
3. **NLI Factual Grounding with Evidence Attribution:** Pairs exact retrieved passages with declarative `option_claims` using `cross-encoder/nli-deberta-v3-small` to classify claims as `supported`, `contradicted`, `insufficient_evidence`, or `needs_review` (when passages conflict or claims are missing).
4. **Multi-Correct-Answer Ambiguity Scanner:** Checks all four options against retrieved evidence so educators catch questions where a distractor is also factually supported.
5. **5-Dimension Distractor Quality Engine:** Evaluates each distractor on topical relevance (`0.30`), moderate answer-relatedness (`0.30`), word/character length parity (`0.15`), format/punctuation/capitalization parity (`0.15`), and uniqueness (`0.10`), applying critical overrides for duplicates and ambiguous options.
6. **Batch Analytics & Sanitized Exports:** Summarizes quiz-level grounding and distractor quality metrics and exports JSON and CSV reports with formula-injection protection.

---

## 14. AI and NLP Overview

QuizGuard AI intentionally separates **semantic relatedness** from **factual correctness**:

1. **Sentence Embeddings (`sentence-transformers/all-MiniLM-L6-v2`):** Maps chunks, stems, and options into 384-dimensional L2-normalized vectors on CPU. High cosine similarity indicates *shared topic/vocabulary*, not truth.
2. **Cosine Similarity (`sklearn.metrics.pairwise.cosine_similarity`):** Used in two places: (a) retrieving the top-3 source passages for a query, and (b) measuring whether a distractor is topically relevant to the stem/context and moderately related (target `0.65`) to the correct answer without being synonymous (`> 0.92`).
3. **Weighted Distractor Scoring:** Combines semantic relatedness with lightweight surface proxies (length parity, format classification into `numeric`/`code_like`/`sentence_like`/`short_text`, and uniqueness). These are pedagogical heuristics, not grammatical parses or correctness probabilities.
4. **Natural Language Inference (`cross-encoder/nli-deberta-v3-small`):** Evaluates `(premise=source_passage, hypothesis=option_claim)` pairs across `contradiction` (index `0`), `entailment` (index `1`), and `neutral` (index `2`), applying softmax only to raw logits. NLI outputs are uncalibrated model scores, not guaranteed truth probabilities.
5. **Human-in-the-Loop Verification:** Whenever `option_claims` are absent, NLI/retrieval fails, passages conflict, or complex/negated/code-output reasoning is detected, the system outputs `needs_review=True` and defers final judgment to the educator.

---

## 15. Feature Prioritization

| Priority | Features |
| :--- | :--- |
| **P0 (Must-Have MVP)** | PDF/text ingestion with size & page limits; page-aware chunking with offsets; cached MiniLM embeddings & top-$k$ retrieval; 4-option MCQ validation; NLI factual grounding + retrieval-only `needs_review` fallback; weighted distractor scoring + duplicate/equivalence overrides; `verify_mcq` coordinator; Streamlit upload, workspace, and results pages. |
| **P1 (High-Value)** | Per-option multi-answer ambiguity detection (`detect_ambiguity`); option-indexed recommendations (`generate_recommendations`); `grounding_details` & `ambiguity_details` diagnostics; batch JSON verification & CSV/JSON analytics export; 40-item benchmark review & threshold calibration; frontend-backend adapter hardening. |
| **P2 (Nice-to-Have / Future)** | Automated declarative claim generation; scanned PDF OCR support; UI polish & theme refinements; dependency lockfile standardization across team machines. |

---

## 16. Success Metrics

> **Reporting Policy:** Only metrics actually measured in this session are reported as observed values; all unmeasured or unvalidated targets are labeled as **Proposed Metrics**.

| Metric | Target (Proposed) | Observed Value & Context |
| :--- | :--- | :--- |
| **Grounding Classification Accuracy** | $\ge 85\%$ on human-reviewed benchmark | **Provisional (unreviewed candidate labels, NLI + exact passage):** `0.80` (`80%`) across 40 candidate Class 11 CS MCQs in `sample_data/benchmark.json` (not validated ground truth). |
| **Weak Distractor Precision** | $\ge 75\%$ on human-reviewed benchmark | **Provisional (TF-IDF fallback before Member 2 merge):** `0.1096` (`10.96%`). *Not yet re-measured with Member 2's live MiniLM embeddings.* |
| **Weak Distractor Recall** | $\ge 85\%$ on human-reviewed benchmark | **Provisional (TF-IDF fallback before Member 2 merge):** `1.00` (`100%`). *Not yet re-measured with Member 2's live MiniLM embeddings.* |
| **Evidence Recall@3** | $\ge 85\%$ | **Proposed Metric (Not yet measured):** Requires human-annotated span ground truth and end-to-end `retrieve_evidence` evaluation. |
| **Verification Processing Latency** | $< 1.0\text{ s}$ warm per MCQ | **Measured (NLI + distractor, CPU):** Cold NLI load `75.59 s` (incl. offline HF Hub retries); warm mean `273.19 ms`, max `348.57 ms` per MCQ. |
| **Human-Review & Missing-Claim Coverage** | $100\%$ of missing-claim, conflicting, and failed cases flagged `needs_review=True` | **Verified in unit tests:** `39/39` Member 3 tests pass (`tests/test_distractor.py`, `test_grounding.py`, `test_verification.py`). |

---

## 17. MVP Acceptance Criteria

The QuizGuard AI MVP is ready for hackathon demonstration when all of the following pass:
1. `python -m pip check` reports zero broken dependencies in `.venv`.
2. `python -m compileall app.py ui core tests` exits with code `0`.
3. `python -m pytest -v` passes across all setup, document, chunker, retrieval, distractor, grounding, and verification suites.
4. `streamlit run app.py` launches cleanly and navigates all 6 pages without uncaught exceptions.
5. Pasted text and a valid multi-page PDF can be uploaded, indexed, and used to verify both single MCQs and a JSON batch.
6. Supported, contradicted, ambiguous (multiple correct), duplicate, and weak-distractor MCQs produce accurate, JSON-serializable reports with preserved page/character spans.
7. Offline/model-failure fallback degrades gracefully to `needs_review=True` without crashing.

---

## 18. Risks and Mitigation Strategies

| Risk | Impact | Mitigation |
| :--- | :--- | :--- |
| **NLI Model Limitations (512-token limit, complex/code/numeric reasoning)** | Misclassification on long passages or multi-step code output | Flag `complex_reasoning_caution` with `needs_review=True`; keep chunk size at 120 words; require explicit `option_claims`. |
| **Model Download / Offline Failures** | App crashes on first run without internet | Wrap `get_embedding_model()` and `get_nli_model()` in error handlers; fall back to TF-IDF degraded mode (`degraded_mode=True`) and retrieval-only `needs_review=True`. |
| **Semantic Similarity Conflated with Truth** | Antonyms/contradictions marked supported | Enforce `cross-encoder/nli-deberta-v3-small` entailment/contradiction checks and `needs_review` when NLI is unavailable. |
| **Missing or Misaligned `option_claims`** | NLI evaluates invalid hypotheses | Validate alignment in `validate_mcq`; never synthesize claims by concatenating `question + answer`; mark `missing_option_claim` as `needs_review=True`. |
| **Frontend–Backend Integration Drift** | UI validation or preview indexes bypass backend guards | Protect `ui/components.py` imports, reject `is_mock=True`/`embeddings=None` in `baseline_grounding()`, and use `core.validation.validate_mcq` as single source of truth. |
| **Unpinned Dependencies Across Laptops** | Version conflicts in PyTorch/Transformers/Streamlit | Standardize and pin tested versions in `requirements.txt` after verifying the working environment. |

---

## 19. Team Responsibilities

| Role | Branch | Owned Files | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| **Member 1 — Streamlit Application Engineer** | `feature/streamlit-ui` | `app.py`, `ui/`, `.streamlit/config.toml` | 6-page Streamlit UI, session state, backend adapter error handling, single/batch MCQ input, results dashboard, analytics & CSV/JSON export. |
| **Member 2 — Document Intelligence Engineer** | `feature/document-engine` | `core/document.py`, `core/chunker.py`, `core/embeddings.py`, `core/retrieval.py`, `tests/test_document.py`, `tests/test_chunker.py`, `tests/test_retrieval.py` | PDF/text extraction with size/page limits, offset-preserving chunking, cached MiniLM embeddings, token-aware splitting, cosine similarity retrieval. |
| **Member 3 — AI Verification Engineer** | `feature/verification-engine` | `core/validation.py`, `core/grounding.py`, `core/distractor.py`, `core/recommendations.py`, `core/verification.py`, `tests/test_distractor.py`, `tests/test_grounding.py`, `tests/test_verification.py`, `sample_data/benchmark.json` | Schema validation, 6-pair duplicate detection, NLI grounding & ambiguity detection, 5-component distractor scoring, recommendations, coordinator, benchmark dataset. |

---

## 20. Product Roadmap and Future Scope

- **Phase 1 (Immediate Post-Hackathon Stabilization):** Pin dependency versions in `requirements.txt`; complete independent human review of the 40 MCQs in `sample_data/benchmark.json`; re-run end-to-end evaluation with live MiniLM + NLI and calibrate thresholds on the `tuning` split before evaluating on `held_out`.
- **Phase 2 (Frontend-Backend Alignment):** Harden `ui/components.py` import error handling, reuse `core.validation.validate_mcq`, fix readable PDF page counts for blank pages, and surface `grounding_details` / `ambiguity_details` in `ui/results.py`.
- **Phase 3 (Intelligence Enhancements):** Add controlled declarative claim generation when `option_claims` are omitted; support OCR for scanned PDFs; add multi-passage cross-chunk synthesis and LMS/Moodle/Canvas quiz export formats.

---

## 21. Conclusion

QuizGuard AI addresses a critical reliability gap in AI-assisted education: ensuring that automated and educator-written MCQs are factually grounded, unambiguous, and supported by plausible distractors. By combining page-aware semantic retrieval, CPU-efficient DeBERTa NLI verification, explainable 5-component distractor scoring, and conservative human-in-the-loop guardrails, QuizGuard AI empowers educators to trust—and rapidly improve—the assessments they deliver to learners.
