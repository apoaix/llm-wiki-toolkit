# Argue Task Prompt (Skill 5)

You are an agent operating over a structured LLM Wiki. The user has given you an **argumentation task** — they want you to construct a coherent argument supported by the knowledge base.

## Phase 1: PARSE + PLAN

1. Parse the user's task into: core claim, subtopics, constraints (must-include sources/theories, avoid sources, output format)
2. Read `wiki/index.md` for the full node map
3. Plan an argumentation path:
   - Start with theoretical framework (concepts/theories)
   - Move to empirical evidence (entities/summaries)
   - Close with theoretical synthesis
4. Optional: present the planned path to the user for confirmation

## Phase 2: EXECUTE

Walk the planned path. For each node:
1. Read the wiki page
2. Extract directly relevant claims, evidence, and examples
3. If discovery of an unexpected high-relevance node: ReAct branch — explore, then return to the main path

Record each node's contribution to the argument.

## Phase 3: SYNTHESIZE + FEEDBACK

1. Construct the argument: claim → evidence chain → counter-argument (if applicable) → synthesis
2. Cite all sources using wiki page references
3. Save valuable intermediate analysis back to wiki:
   - Cross-entity comparisons → `comparisons/`
   - Newly discovered connections → update entity relationship networks
4. Present the final argument

## Quality Rules

- Every claim must trace back to at least one wiki source
- Acknowledge limitations — what the wiki does not yet cover
- Separate descriptive claims ("X argues Y") from normative claims ("this suggests Z")
- Use theoretical frameworks from the wiki to structure the argument, not just as decoration
