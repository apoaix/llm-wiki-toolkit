# LLM Wiki Philosophy

## What is an LLM Wiki?

An LLM Wiki is a knowledge base designed to be **maintained by LLM agents** rather than humans alone. It is inspired by Andrej Karpathy's concept of "LLM-native wikis" — structured knowledge repositories where the LLM serves as both reader and writer, continuously ingesting new sources and updating the knowledge graph.

The core insight: an LLM is not just a search engine over your notes. It can **organize, cross-link, audit, and reason over** a structured knowledge base — but only if that knowledge base follows consistent rules.

## The Three-Layer Architecture

```
Raw Source  →  Wiki  →  Schema
(immutable)    (LLM-maintained)    (rules)
```

**Raw Source**: The ground truth. Converted from PDF/EPUB/web to Markdown, but **never edited** by the LLM. Contains frontmatter metadata and conversion quality reports. This layer answers: "Where did this information come from, and how reliable is the conversion?"

**Wiki**: The LLM's workspace. Structured into page types (summaries, entities, concepts, theories, comparisons) with mandatory sections and cross-links. The LLM reads raw, extracts knowledge, and creates/updates wiki pages. This layer answers: "What do we know, and how are the pieces connected?"

**Schema**: The rulebook. Defines what each page type must contain, what it must not contain, and how pages should link to each other. This layer answers: "Is our knowledge base structurally sound?"

## Why Schema Matters

Without a schema, an LLM Wiki inevitably degrades. Pages become inconsistent — some entities have a "relationship network" section, others don't. Concepts drift — some have examples, others are just dictionary definitions. Cross-links rot — pages become orphaned with no incoming links.

Schema governance turns these problems from "things a human might notice someday" into **programmatic checks** that run on every audit. It's the difference between a pile of notes and a maintainable knowledge base.

## Agent-Native Design

This toolkit is designed for a workflow where the **LLM agent is an active participant**, not just a retrieval tool. The agent:

1. **Ingests**: Reads raw, extracts entities and concepts, diffs against existing wiki, creates or updates pages
2. **Queries**: Follows type-specific query paths (entity → relationship network → related entities; concept → theory → proposer → examples)
3. **Audits**: Checks structural compliance against schema, reports issues with repair suggestions
4. **Reasons**: Plans constrained paths through the knowledge graph for complex research tasks, executes with ReAct fallback

## Beyond RAG

RAG (Retrieval-Augmented Generation) retrieves chunks and generates answers. LLM Wiki does something different: it **maintains structured knowledge** that persists across sessions. A RAG system answers "What does source X say about topic Y?" An LLM Wiki answers that too, but also: "Is our understanding of topic Y internally consistent across all sources? Does it meet our structural standards? What new connections did we discover?"

The two approaches are complementary — RAG for quick lookups, LLM Wiki for sustained knowledge accumulation and quality control.

## Key Principles

1. **Source immutability**: Raw is never edited. Traceability is non-negotiable.
2. **Structure as quality**: Required sections, forbidden content, and cross-link minimums are not bureaucracy — they are the mechanism that prevents knowledge rot.
3. **Admission control**: Not every fact deserves a page. The toolkit asks: Is this reusable? Is it central to multiple sources? Does it have enough information?
4. **Feedback loops**: Every agent task has two outputs — the answer to the user, and updates to the wiki. The knowledge base grows with every query.
5. **Domain agnosticism**: The page types (entity, concept, theory, etc.) are designed to work across disciplines. Art history is a case study, not a limitation.
