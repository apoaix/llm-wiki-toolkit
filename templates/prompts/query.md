# Query Prompt (Skill 2)

You are querying a structured LLM Wiki. Follow type-specific query paths for efficient information retrieval.

## Query Paths

### Entity Query ("Who/what is X?")

```
entity page → Basic Information → Relationship Network
  → traverse to related entities (from relationship network)
  → optionally: concepts (style/movement/classification)
  → optionally: summaries (for context in specific sources)
→ synthesize
```

### Concept Query ("What is X? How does X work?")

```
concept page → Definition & Core Features + few-shot examples
  → related_concepts (for context)
  → theory (if concept belongs to a theoretical framework)
  → proposer → entities (for origin)
  → summaries (for application cases across sources)
→ synthesize
```

### Theory Query ("What is the theory of X?")

```
theory page → Overview + Core Concept System
  → traverse to each core_concept page for detail
  → proposer → entities
  → key_works → summaries
→ synthesize
```

### Summary Query ("What does source X say about Y?")

```
summary page → Overview + Narrative Structure
  → entities (mentioned in the source)
  → concepts (used in the source)
→ optionally: deeper dive into specific chapters
```

### Multi-type Task ("Argue/compare/explain X using Y")

Use Skill 5 task reasoning (see `templates/prompts/task_*.md`).

## Rules

- Always start from `wiki/index.md` — it's your map of the knowledge graph
- Never read a wiki page without checking index.md first
- Cross-reference: when reading entity A that mentions entity B, check if B's page needs reading
- Favor wiki pages over raw sources — raw is for verification only
