# Quickstart

## 5-Minute Setup

```bash
# 1. Initialize a new LLM Wiki project
llm-wiki init my-research-wiki
cd my-research-wiki

# This creates:
#   raw/           — place your source Markdown here
#   wiki/          — LLM-maintained knowledge pages
#   wiki/index.md  — entry point for all agent operations
#   wiki/log.md    — operation log
#   wiki/schema.yaml — machine-readable structure rules
#   CLAUDE.md      — agent instruction file (generated from template)
#   output/        — task results
```

## First Ingest

```bash
# 2. Place a raw Markdown file (e.g., from Skill 1 conversion or Skill 4 acquisition)
cp my_book_chapter.md raw/

# 3. Open Claude Code in the project directory
claude

# 4. Ask the agent to ingest
> ingest raw/my_book_chapter.md
```

The agent will:
1. Read the raw file
2. Extract entities, concepts, and key arguments
3. Compare against `wiki/index.md`
4. Create or update wiki pages
5. Update index and log

## Run an Audit

```bash
# From CLI (Phase 2)
llm-wiki audit wiki/

# Or via agent
> audit wiki
```

The audit checks: required frontmatter, required sections, forbidden content, wikilink counts, orphan pages, index coverage.

## Task Reasoning

```bash
# Via agent
> compare concept_A and concept_B
> argue the relationship between X and Y, using Z's framework
> explain entity_A with examples from the wiki
```

The agent plans a path through the knowledge graph, executes queries, and synthesizes findings. Valuable intermediate results are saved back to the wiki.

## What's Next

- Add more raw sources as you find them — re-run ingest
- Run audits periodically to catch structural drift
- Use task reasoning to generate papers, comparisons, and research notes
- Customize `wiki/schema.yaml` for your domain's specific page types
