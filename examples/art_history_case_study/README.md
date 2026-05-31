# Case Study: Art History Research — Rococo Salons & Bourdieu's Distinction

This case study demonstrates LLM Wiki Toolkit in a real research workflow: an art history thesis analyzing 18th-century Parisian salon exhibitions through Pierre Bourdieu's sociological theory of cultural capital.

## Context

- **Thesis**: *The Capitalization of Taste: Network Circulation and Class Distinction in Rococo Salons from a Bourdieusian Perspective* (品味的资本化：布迪厄视阈下洛可可沙龙的网络流转与阶层区隔)
- **Course**: Rococo Art (洛可可美术), Central Academy of Fine Arts
- **Duration**: ~1 month, single researcher + LLM agent

## Knowledge Base Scale

| Source Type | Count | Details |
|-------------|-------|---------|
| Academic books (PDF/EPUB) | 13 | Bourdieu (6), Crow, Goodman, Gombrich, Bailey, Birnbaum, Jones, textbooks (4) |
| Web encyclopedia pages | 36 | Artists, patrons, dealers, critics, concepts, institutions, artworks |
| Archival database records | 33 | INHA salon exhibition catalogues (1704-1789), full livret transcriptions |
| Resulting wiki pages | ~50 | Summaries (13), Entities (24), Concepts (13), Theory (1), Comparisons (1) |

## Workflow

```
引用材料整合/ ──Skill 1──→ raw/ ──Skill 2──→ wiki/ ──Skill 5──→ output/
(original PDFs)   (convert)    (13 books)   (organize)   (~50 pages)  (reason)    (paper)
```

1. **Skill 1**: Converted 13 books (PDF/EPUB) to Markdown, including OCR for image-based Chinese PDFs (RapidOCR, ~960 pages total)
2. **Skill 4**: Acquired 36 Wikipedia pages via API + 33 INHA salon catalogues via AJAX endpoints
3. **Skill 2**: Iterative ingestion — ~50 wiki pages created/updated, all with cross-links, relationship networks, and few-shot examples
4. **Skill 3**: Two audit cycles — identified 5 entities missing relationship networks, 2 summaries missing narrative structure
5. **Skill 5**: Path-planned task reasoning produced 6 thesis sections (破题 through 结论)
6. **Final output**: Compressed to ~2,500-character course paper

## Key Wiki Pages (Selection)

- `wiki/entities/antoine_watteau.md` — Watteau entity (gold standard, Wikipedia depth)
- `wiki/concepts/cultural_capital.md` — Bourdieu's three forms with salon few-shots
- `wiki/theory/bourdieu_distinction_theory.md` — Full theory system: capital → field → habitus → distinction
- `wiki/comparisons/salon_field_network.md` — Network analysis of four node types

## Network Visualization

![Salon Field Network](paper_output/salon_field_network.png)

17 nodes, 21 edges. Four node types: patrons (gold), artists (coral), dealers (green), critics (blue). Edges colored by relationship type (patronage, criticism positive/negative, dealer-artist).

## Lessons Learned

1. **Schema matters**: Without structure enforcement, ~20% of wiki pages were missing required sections after the first ingest pass
2. **Admission control matters**: The initial ingest created overly granular pages; the policy was added in the second iteration
3. **OCR quality is domain-dependent**: Chinese OCR (RapidOCR) was 99%+ accurate; English word spacing required post-processing (wordninja)
4. **Agent planning works**: Skill 5's constrained path planning over index.md successfully routed complex tasks like "argue the formation of the salon field"
