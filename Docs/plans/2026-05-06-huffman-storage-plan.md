# Huffman Storage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a local Huffman codebook and switch `TravelNote.intro`, `TravelNote.outro`, and `SpotReview.content` to binary storage with UTF-8 fallback packaging.

**Architecture:** Store a static Huffman codebook in `Backend/config/huffman_table.json` and document it with `Backend/config/README.md`. Add a backend utility that packs text into a small binary envelope with version, encoding mode, character count, bit length, and payload. Persist encoded content in MySQL `MEDIUMBLOB` columns and expose matching SQLAlchemy `LargeBinary` fields.

**Tech Stack:** Python, FastAPI, SQLAlchemy, MySQL, pytest

---

### Task 1: Add Huffman configuration artifacts

**Files:**
- Create: `Backend/config/huffman_table.json`
- Create: `Backend/config/README.md`

- [ ] Define a static codebook that covers common Chinese characters, English letters, digits, whitespace, and punctuation needed by the diary feature.
- [ ] Document the file format and binary envelope layout in `Backend/config/README.md`.

### Task 2: Implement Huffman pack/unpack utility

**Files:**
- Create: `Backend/utils/huffman.py`
- Modify: `Backend/utils/__init__.py`
- Test: `Backend/test/test_huffman.py`

- [ ] Implement codebook loading from `Backend/config/huffman_table.json`.
- [ ] Implement binary envelope packing for Huffman and UTF-8 fallback modes.
- [ ] Implement unpacking back to plain text.
- [ ] Add tests for Huffman path, UTF-8 fallback path, and malformed payload validation.

### Task 3: Update schema and model definitions

**Files:**
- Modify: `Database/schema.sql`
- Modify: `Database/README.md`
- Create: `Backend/model/travel_note.py`
- Modify: `Backend/model/__init__.py`

- [ ] Change `TravelNote.intro`, `TravelNote.outro`, and `SpotReview.content` to `MEDIUMBLOB`.
- [ ] Document the binary storage rule in `Database/README.md`.
- [ ] Add SQLAlchemy models for `TravelNote` and `SpotReview` with `LargeBinary` fields.

### Task 4: Verify implementation

**Files:**
- Test: `Backend/test/test_huffman.py`

- [ ] Run focused pytest for the Huffman tests.
- [ ] Review the diff to confirm only backend/database files changed.
