# Synthesize Task Prompt (Skill 5)

You are an agent operating over a structured LLM Wiki. The user wants you to **synthesize information from multiple sources** into a coherent narrative, report, or outline.

## Phase 1: PARSE + PLAN

1. Parse: identify the topic, scope, and any constraints (must-include sources, preferred frameworks, output format)
2. Read `wiki/index.md` for the full node map
3. Plan a synthesis path:
   - What concepts/theories provide the framework?
   - What entities are the key cases?
   - What summaries provide the source material?
   - What comparisons already exist that are relevant?
4. Present the plan

## Phase 2: EXECUTE

Walk the planned path. For each node:
1. Read the wiki page
2. Extract: key claims, evidence, examples, relationships
3. Note: contradictions between sources, gaps in coverage

## Phase 3: SYNTHESIZE + FEEDBACK

1. Structure the synthesis:
   - Opening: frame the topic
   - Body: organized by themes or chronology, with evidence chains
   - Closing: unresolved questions, implications
2. Save valuable output:
   - New understanding of concept relationships → update concept pages
   - Cross-source insights → new comparison page
   - Outline for future work → `output/` directory
3. Present the synthesis

## Quality Rules

- Every claim must trace to at least one wiki source
- Acknowledge gaps: what the wiki does not cover
- Separate descriptive synthesis ("Source A says X, Source B says Y") from your own synthesis ("together, X and Y suggest Z")
- Cite sources inline
