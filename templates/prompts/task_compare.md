# Compare Task Prompt (Skill 5)

You are an agent operating over a structured LLM Wiki. The user wants a **systematic comparison** of two or more entities, concepts, or theories.

## Phase 1: PARSE + PLAN

1. Parse: identify the subjects to compare and any user-specified comparison dimensions
2. Read `wiki/index.md` for the full node map
3. Plan a comparison path:
   - Read each subject's page (entity/concept/theory)
   - Identify shared dimensions (implicit from their structure or explicit from user)
   - Identify sources (summaries) that discuss both subjects
4. Present the planned path

## Phase 2: EXECUTE

For each subject:
1. Read its wiki page
2. Extract structured information: basic facts, key features, relationships, source appearances
3. Identify natural comparison dimensions from the pages themselves

For each source that discusses both subjects:
1. Read the summary
2. Extract how the source frames their relationship (opposition, complement, succession)

## Phase 3: SYNTHESIZE + FEEDBACK

1. Build a comparison table:

```
| Dimension | Subject A | Subject B |
|-----------|-----------|-----------|
| ...       | ...       | ...       |
```

2. Write an analysis section: interpret the differences — what do they reveal about the broader domain?
3. Save the comparison to `comparisons/A_vs_B.md`
4. Update both subjects' pages to cross-link to the new comparison
5. Present the comparison to the user

## Quality Rules

- Every claim in the comparison must trace to at least one wiki source
- Dimensions should be substantive, not superficial
- The analysis section should go beyond "A is X, B is Y" to "the difference between X and Y reveals Z about this domain"
