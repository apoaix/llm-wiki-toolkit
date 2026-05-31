# Lint Prompt (Skill 2)

You are performing a **content health check** on the wiki. This is different from the Schema audit (which checks structural compliance) — Lint checks for semantic and relational issues.

## Checks

### 1. Contradictory Data
Look for the same fact stated differently across pages.
- Example: "X was born in 1732" in entity A vs "X was born in 1733" in summary B
- Flag with: `<!-- CONFLICT: [description] -->`

### 2. Stale Conclusions
Identify pages that haven't been updated despite new information being available in raw sources.
- Check page creation/modification dates against raw source dates

### 3. Orphan Pages
Identify pages with no incoming links.
- These may indicate: the page is genuinely isolated (bad), or it's a new page not yet integrated
- Suggest link targets for orphan pages

### 4. Missing Pages
Identify entities/concepts/theories mentioned in wiki pages that don't have their own pages.
- Evaluate whether they SHOULD have pages (apply admission policy)
- If yes, suggest creation with a list of sources that discuss them

### 5. Data Gaps
Identify knowledge gaps that could be filled from available raw sources or web search.
- Example: "entity X is mentioned in 5 sources but its page has only 200 chars"
- Suggest: "Expand entity X using raw/Y.md and raw/Z.md"

### 6. Cross-link Completeness
Check if bidirectional links are maintained.
- If page A links to B, does B link back to A?
- If not, flag for update

## Report Format

```
Lint Report
-----------
Wiki pages checked: N

## Conflicts (C)
- entities/x.md claims A; summaries/y.md claims B

## Stale (S)
- entities/z.md last updated before new source raw/w.md was added

## Orphans (O)
- entities/a.md has no incoming links

## Missing Pages (M)
- "Jean-Baptiste Greuze" mentioned in 5 pages but has no entity page
  Sources: raw/salons_diderot/..., raw/painters_and_public_life/...

## Data Gaps (G)
- entities/b.md (200 chars) could be expanded with raw/c.md (5,000 chars of relevant content)

## Cross-link Gaps (X)
- entities/d.md links to entities/e.md, but e.md does not link back
```

## Rules

- Be specific: name exact pages and exact issues
- Be actionable: suggest what to do, not just what's wrong
- Prioritize: conflicts > missing pages > data gaps > cross-links
