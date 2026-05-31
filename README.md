# LLM Wiki Toolkit

**A modular skill system for building, maintaining, auditing, and querying LLM-native research wikis.**

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## Overview

Researchers work with fragmented PDFs, books, notes, web pages, and datasets. LLM Wiki Toolkit turns them into a structured, auditable, agent-maintained Markdown knowledge base — not just a collection of notes, but a queryable, evolvable knowledge graph with schema-enforced quality control.

### Why This Is Different

Most research tools fall into two camps:
- **RAG systems**: Search chunks, get answers — but no persistent, structured knowledge
- **Note-taking apps**: Manual organization — but no automated quality control or agent integration

LLM Wiki Toolkit occupies a third space: **schema-governed, agent-maintained, feedback-oriented knowledge infrastructure.** It doesn't just store information — it enforces structure, detects gaps, traces sources, and enables agents to plan and execute complex research tasks over the knowledge graph.

## Quick Install

```bash
pip install llm-wiki-toolkit
```

## Quickstart

```bash
# Initialize a new wiki project with agent prompt pack
llm-wiki init my-research-wiki --agent claude-code

cd my-research-wiki

# Convert a document
llm-wiki convert sources/book.epub --output raw/

# Acquire seed materials for a new domain
llm-wiki acquire --recipe sources.yaml --output raw/web/

# Audit wiki structure
llm-wiki audit wiki/

# Launch Claude Code agent
claude
> ingest raw/book_chapter_03
> audit wiki
> compare concept_A and concept_B
```

## The Five Skills

| Skill | CLI | Type | Function |
|-------|-----|------|----------|
| **Skill 1: Convert** | `llm-wiki convert` | Python toolkit | Heterogeneous documents → structured Markdown with unified frontmatter, conversion reports, and quality metadata |
| **Skill 2: Organize** | Agent workflow (prompt pack) | LLM Agent + Python utilities | Raw Markdown → cross-linked wiki pages with admission control, evidence discipline, and bidirectional backlinks |
| **Skill 3: Audit** | `llm-wiki audit` | Python toolkit | Schema compliance checking — frontmatter validation, required section detection (bilingual), forbidden content scanning, wikilink integrity, orphan detection |
| **Skill 4: Acquire** | `llm-wiki acquire` | Python toolkit | Domain bootstrapping from Wikipedia API, web pages, and source recipes with dedup and reliability metadata |
| **Skill 5: Reason** | Agent workflow (prompt pack) | LLM Agent | Constrained knowledge graph traversal for explaining, comparing, arguing, and synthesizing — with answer + wiki feedback loop |

## Architecture

```
sources/ ──Skill 1──→ raw/ ──Skill 2──→ wiki/ ──Skill 5──→ output/
(PDF/EPUB)   (convert)   (read-only)   (organize)   (knowledge)   (reason)    (papers)
                                               ↑            ↑            ↑
                                      Skill 4 ─┘  Skill 3 ───┘            │
                                     (acquire)    (audit)                  │
                                               └──────────────────────────┘
                                              All governed by schema.yaml
```

### Three-Layer Data Model

- **Raw Layer**: Immutable Markdown — converted from documents with unified frontmatter and quality reports. Never edited by LLM.
- **Wiki Layer**: LLM-maintained structured knowledge — summaries, entities, concepts, theories, comparisons. Densely cross-linked with source anchors.
- **Schema Layer**: Machine-readable rules (`schema.yaml`) governing page structure — required fields, forbidden content, quality gates, naming conventions.

## Features in Depth

### Document Conversion (Skill 1)
- Unified `DocumentConverter` interface with `detect()` + `convert()` → `ConversionResult`
- EPUB, text PDF, image PDF (OCR) support — extensible to DOCX, HTML
- Every output carries unified frontmatter and `conversion_report.json`

### Schema-Governed Audit (Skill 3)
- Bilingual section matching (Chinese/English)
- Checks: required frontmatter fields, required/forbidden sections, forbidden content, wikilink integrity, orphan pages, char count thresholds
- Output: structured `AuditReport` (text or JSON) with error/warning/info severity levels

### Cold-Start Acquisition (Skill 4)
- Declarative source recipes (`sources.yaml`): Wikipedia API, URLs, local files
- Automatic metadata injection: `source_type`, `reliability`, `retrieved_at`
- Content dedup via URL canonicalization

### Agent Workflow (Skills 2 & 5)
- **Ingest**: Diff → Route → Update/Create state machine with admission control
- **Query**: Type-specific traversal paths (entity → relationship network; concept → theory → examples)
- **Lint**: Semantic health checks (contradictions, stale pages, data gaps)
- **Reason**: Three-phase execution (Parse+Plan → Execute → Synthesize+Feedback) with constrained path planning over the knowledge graph

## Project Status

All four phases complete. MVP scope includes:
- ✅ Schema governance engine (`llm-wiki audit`)
- ✅ Project initializer (`llm-wiki init --agent claude-code`)
- ✅ Document conversion (`llm-wiki convert`)
- ✅ Source acquisition (`llm-wiki acquire`)
- ✅ Agent prompt pack (8 templates for Skills 2/5)
- ✅ Bilingual section matching
- ✅ Case study with real research validation

## Case Study

Validated on a real research workflow: an art history thesis processing **13 academic books, 36 Wikipedia pages, and 33 archival salon records** (INHA database, 1704–1789). Results:
- 50-page structured knowledge graph built with Schema-enforced quality
- Audit engine detected 24 structural errors and 61 warnings on first pass
- Agent task reasoning produced a complete thesis from knowledge graph traversal

See `examples/art_history_case_study/` for details.

## Docs

- `docs/philosophy.md` — LLM Wiki methodology
- `docs/architecture.md` — Three-layer design explained
- `docs/skill_specs.md` — Complete specification for all five skills
- `docs/quickstart.md` — 5-minute setup guide

## Development

```bash
git clone https://github.com/yourusername/llm-wiki-toolkit.git
cd llm-wiki-toolkit
pip install -e .
llm-wiki init test-project --agent claude-code
```

## License

MIT
