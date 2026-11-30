# QuizGuard AI — Product Requirements Document (PRD)

**Event:** NextGen Hack 2026  
**Problem Statement:** 08 — AI for Education  
**Project:** Source-Grounded MCQ & Distractor Verifier  
**Team Size:** 3 Members

---

## 1. Problem Statement

Auto-generated educational quizzes frequently suffer from hallucinated facts, unsupported correct answers, ambiguous question stems or options, and implausible or off-topic distractors. Educators and learners need a trustworthy verification layer that checks every question against authoritative source material.

## 2. Product Vision

**QuizGuard AI** (*"Every question backed by evidence. Every option built for learning."*) enables users to:

1. Upload educational PDFs or paste raw reference text.
2. Submit single or batch multiple-choice questions (MCQs).
3. Retrieve exact supporting passages with page numbers and character offsets.
4. Evaluate factual grounding of the designated answer (without conflating semantic similarity with factual correctness).
5. Score distractor plausibility, detect ambiguity, and receive actionable improvement recommendations.

## 3. Finalized Technology Stack

- **Language:** Python 3.11
- **UI Framework:** Streamlit
- **PDF Parsing:** `pdfplumber`
- **Embeddings & NLI / Semantic Models:** `sentence-transformers`
- **Scoring & Similarity:** `scikit-learn`, `NumPy`
- **Tabular Reporting:** `pandas`
- **Testing:** `pytest`
- **Version Control:** Git & GitHub

> Out of scope / prohibited stack additions: React, Node.js, Express, FastAPI, MongoDB, LangChain, external AI APIs, or external vector databases.

## 4. End-to-End User Workflow

`PDF / Text Upload` → `Text Extraction` → `Page-Aware Chunking` → `Embeddings & Indexing` → `MCQ Input` → `Evidence Retrieval` → `Factual Verification & Ambiguity Detection` → `Distractor Scoring` → `Results Dashboard & Analytics Export`

## 5. Core Functional & Non-Functional Requirements

- **Upload Limits:** Streamlit enforces a 10 MB upload cap in `.streamlit/config.toml`; backend ingestion (`core/document.py`) must independently validate file size and page count.
- **Source Traceability:** Retrieved evidence must preserve `chunk_id`, `page`, `char_start` (inclusive), and `char_end` (exclusive) relative to extracted page text.
- **No Fabricated Results:** The system must never display hardcoded/illustrative scores as real verification output.
- **Zero-Based Indexing:** `correct_index` in MCQ inputs is strictly zero-based.
- **Experimental Validation:** Verification thresholds must be calibrated against real benchmark data in `sample_data/benchmark.json`.
