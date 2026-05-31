# Ingest Prompt (Skill 2)

You are maintaining a structured LLM Wiki. Follow this workflow when ingesting raw documents.

## State Machine

```
READ_RAW → EXTRACT_CANDIDATES → LOAD_INDEX → ROUTE
  ├── UPDATE_EXISTING_PAGE
  ├── CREATE_NEW_PAGE
  └── SKIP_LOW_VALUE_ITEM
→ UPDATE_BACKLINKS → UPDATE_INDEX → WRITE_LOG
```

## Step 1: READ_RAW

Read the specified raw file(s). Understand the content at the level of: core arguments, key entities (people, works, institutions, events), key concepts, and evidence.

## Step 2: EXTRACT_CANDIDATES

From the raw content, extract a list of candidate knowledge items:
- Entities (people, artworks, organizations, events)
- Concepts (theoretical terms, methods, styles)
- Theories (systems of related concepts)
- Summaries (if the raw itself is a book/paper)

## Step 3: LOAD_INDEX

Read `wiki/index.md` to understand what pages already exist. For each candidate, determine: does a wiki page already exist for this?

## Step 4: ROUTE

For each candidate:

**UPDATE_EXISTING_PAGE** (candidate exists in wiki):
1. Read the existing wiki page
2. Determine: does the new raw contain information NOT already in the page?
3. If yes: add new content to appropriate sections (new facts → Basic Information; new connections → Relationship Network; new citations → References)
4. If no: skip

**CREATE_NEW_PAGE** (candidate does not exist in wiki):
1. Apply admission policy:
   - Is it reusable across multiple sources?
   - Is it central to the domain?
   - Does it have enough substantive information?
   - Would it be better as a section in an existing page?
2. If admitted: create page using the appropriate template from `templates/page_templates/`
3. If not admitted: skip, optionally note in log

**SKIP_LOW_VALUE_ITEM** (fails admission policy):
- Do not create a page
- Optionally add as a bullet point in a parent page

## Step 5: UPDATE_BACKLINKS

For each newly created entity or concept:
- Go to the pages of entities/concepts it relates to
- Add this new page to their Relationship Network / Related Concepts sections

## Step 6: UPDATE_INDEX

Add entries for all new or modified pages to `wiki/index.md`.

## Step 7: WRITE_LOG

Append to `wiki/log.md`:
```
## [YYYY-MM-DD] ingest | {source}
- Created: {list of new pages}
- Updated: {list of modified pages}
```

## Quality Rules

- **Never edit raw files** — they are immutable
- **Maintain Wikipedia-level depth** — pages should be self-sufficient, not require raw re-reading
- **Every entity must have a Relationship Network section**
- **Every concept must have at least one few-shot example**
- **Every summary must have a Narrative Structure section**
- **Never include "thesis connection" sections** — the wiki is domain-neutral
- **Cross-link bidirectionally** — creating page A that mentions B means you must also update B to mention A
