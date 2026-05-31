# Skill Specifications

Each skill is a self-contained capability with defined inputs, outputs, and quality gates.

## Skill 1: Format Conversion

**Function**: Convert heterogeneous documents (PDF, EPUB) into structured, source-preserving Markdown raw files.

**Type**: Python toolkit

**Input**: PDF (text/image/mixed), EPUB files  
**Output**: `raw/{document}/*.md` — chapter-split Markdown with: unified frontmatter, extracted images in `assets/`, conversion quality report (`conversion_report.json`)

**Quality gates**:
- All output carries unified frontmatter (`type: raw_document`, `source_format`, `converter`, `pages`, `language`)
- Image-based PDFs produce OCR confidence scores
- Conversion report records: pages processed, chapters detected, images extracted, low-quality page warnings

**Key abstractions**:
- `DocumentConverter` base class with `detect()` and `convert()` interface
- `EpubConverter`, `TextPdfConverter`, `ImagePdfConverter`, `MixedPdfConverter` implementations
- Extensible: `DocxConverter`, `HtmlConverter`

---

## Skill 2: Wiki Organization

**Function**: Transform raw Markdown into a dense, cross-linked, maintainable wiki.

**Type**: Agent workflow + Python utilities

**Input**: `raw/` files selected by user  
**Output**: Created or updated wiki pages (`summaries/`, `entities/`, `concepts/`, `theory/`, `comparisons/`)

**Core mechanism**: Diff → Route → Update/Create state machine

```
READ_RAW → EXTRACT_CANDIDATES → LOAD_INDEX → ROUTE
  ├── UPDATE_EXISTING_PAGE (new info found)
  ├── CREATE_NEW_PAGE (no existing page)
  └── SKIP_LOW_VALUE_ITEM (fails admission policy)
→ UPDATE_BACKLINKS → UPDATE_INDEX → WRITE_LOG
```

**Admission policy**: Before creating a page, the agent evaluates:
- Is this knowledge reusable across multiple sources?
- Is it central to understanding the domain?
- Does it have enough substantive information?
- Would it be better as a section inside an existing page?

**Evidence discipline**: Every wiki page must trace claims back to raw sources with source anchors.

**Python utilities**: Index reader, frontmatter parser, wikilink extractor, page existence checker — these are deterministic and don't require LLM.

**Agent component**: The LLM handles understanding, extraction, writing, and updating — guided by prompt templates and constrained by schema.

---

## Skill 3: Schema Audit

**Function**: Programmatic quality control for LLM-maintained Markdown wikis.

**Type**: Python toolkit

**Input**: `wiki/` directory + `schema.yaml`  
**Output**: Audit report with errors, warnings, and repair suggestions

**Checks**:
- **Structural**: Required frontmatter fields present, required sections exist, forbidden sections absent
- **Relational**: Wikilink counts, orphan page detection, backlink analysis, index coverage
- **Content quality**: Few-shot examples present (concepts), relationship network populated (entities), narrative structure (summaries)
- **Naming**: File naming convention compliance

**CLI**:
```bash
llm-wiki audit wiki/                          # Full audit
llm-wiki audit wiki/ --errors-only            # Errors only
llm-wiki audit wiki/ --fix-suggestions       # Generate repair prompts
llm-wiki audit wiki/ --page entities/foo.md  # Single page
```

**Output example**:
```
Audit Summary
-------------
Pages scanned: 52
Valid: 43 | Warnings: 17 | Errors: 6

Errors:
  entities/foo.md — missing required section: 关系网络
  concepts/bar.md — missing examples (< 1)

Warnings:
  entities/qux.md — orphan page (no backlinks)
  summaries/baz.md — index entry missing
```

**Key abstraction**: `SchemaValidator` loads `schema.yaml`, walks wiki pages, produces structured `AuditReport`.

---

## Skill 4: Cold-Start Acquisition

**Function**: Bootstrap a new domain by acquiring seed materials from web, APIs, and local sources.

**Type**: Python toolkit

**Input**: Source recipe file (`sources.yaml`)  
**Output**: `raw/web/{category}/*.md` — Markdown files with source metadata

**Source recipe format**:
```yaml
sources:
  - name: wikipedia_seed
    type: wikipedia
    pages:
      - Pierre Bourdieu
      - Cultural capital
  - name: web_pages
    type: urls
    urls:
      - https://example.com/article
  - name: local_folder
    type: local
    path: ./my_sources
```

**Quality**: Each acquired file carries `source_type`, `source_url`, `retrieved_at`, `reliability` (primary/secondary/tertiary) in frontmatter.

**Dedup**: Content hashing and URL canonicalization to avoid duplicates.

**Extensible**: Domain-specific scrapers (e.g., academic databases) live in `examples/`, not in the core toolkit.

---

## Skill 5: Agentic Task Reasoning

**Function**: Execute complex research tasks through constrained knowledge graph traversal.

**Type**: Agent workflow (prompt pack)

**Input**: User task + constraints (must-include, avoid, output type)  
**Output**: Synthesized answer + wiki updates (new comparisons, updated relationships, new concepts)

**Task types**:
- `explain` — Explain a concept/entity with cross-references
- `compare` — Multi-subject comparison with structured output
- `argue` — Build an argument with evidence chain
- `research` — Open-ended exploration of a question
- `synthesize` — Integrate multiple sources into coherent narrative

**Three-phase execution**:
1. **PARSE + PLAN**: Parse constraints → read index.md → plan optimal path through wiki pages → (optional: confirm with user)
2. **EXECUTE**: Walk the planned path, ReAct only for unexpected high-relevance discoveries
3. **SYNTHESIZE + FEEDBACK**: Integrate findings → save valuable analysis back to wiki (comparisons, relationship updates) → present output

**Modes**:
- `read-only`: Query only, no wiki modifications
- `suggest`: Show proposed changes, ask for confirmation
- `write`: Full read-write access
