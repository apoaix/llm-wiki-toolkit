# Architecture

## Three-Layer Data Model

```
┌─────────────────────────────────────────────┐
│                  Schema                      │
│         wiki/schema.yaml + schema.md         │
│        (rules governing all layers)          │
├─────────────────────────────────────────────┤
│                   Wiki                       │
│   summaries/ entities/ concepts/ theory/     │
│   comparisons/  (+ extensible types)         │
│        (LLM-maintained knowledge)            │
├─────────────────────────────────────────────┤
│                 Raw Source                   │
│       Markdown with conversion metadata      │
│            (immutable, traceable)            │
└─────────────────────────────────────────────┘
```

## Skill Interaction Flow

```
                    ┌──────────┐
                    │  Skill 4 │──→ Web/API → raw/web/
                    │ Acquire  │──→ Local → raw/
                    └──────────┘
                         │
                         ▼
┌──────────┐      ┌──────────┐      ┌──────────┐
│  Skill 1 │──→   │  Skill 2 │──→   │  Skill 5 │──→ output/
│ Convert  │ raw/ │ Organize │ wiki │  Reason  │
│ PDF/EPUB │      │Raw→Wiki  │      │Wiki→Task │
└──────────┘      └──────────┘      └──────────┘
                         │                  │
                         ▼                  ▼
                    ┌──────────┐      comparisons/
                    │  Skill 3 │      updated entities
                    │  Audit   │      updated concepts
                    │ Schema   │
                    └──────────┘
```

## Key Design Principles

1. **Separation of concerns**: Skills 1/3/4 are deterministic Python tools; Skills 2/5 are LLM agent workflows. The boundary is explicit.

2. **Schema as interface**: `schema.yaml` is the contract between human design, Python validation, and LLM behavior. All three read and respect the same specification.

3. **Immutability at the bottom**: Raw files are never edited. This ensures every wiki claim can be traced back to an unmodified source.

4. **Feedback at the top**: Skill 5 tasks produce two outputs — user-facing answer + wiki updates. The knowledge base grows with every query.

5. **Domain agnosticism**: Page types (entity, concept, theory, etc.) are designed for any discipline. Domain-specific scrapers live in `examples/`, not in core.
