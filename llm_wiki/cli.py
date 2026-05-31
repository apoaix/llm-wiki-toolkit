"""CLI entry point for llm-wiki-toolkit."""

import argparse
import sys
from pathlib import Path

from llm_wiki.core.schema import load_schema
from llm_wiki.core.audit import Auditor


def cmd_audit(args):
    """Run schema audit on a wiki directory."""
    wiki_dir = Path(args.wiki_dir)
    if not wiki_dir.exists():
        print(f"Error: wiki directory not found: {wiki_dir}")
        return 1

    schema_path = Path(args.schema) if args.schema else wiki_dir / "schema.yaml"
    if not schema_path.exists():
        print(f"Error: schema file not found: {schema_path}")
        print("  Create one with: llm-wiki init <project>")
        return 1

    schema = load_schema(schema_path)
    auditor = Auditor(schema, wiki_dir)

    if args.page:
        report = auditor.audit_page(args.page)
    else:
        report = auditor.audit_all(errors_only=args.errors_only)

    if args.format == "json":
        print(report.to_json())
    else:
        print(report.summary())

    return 0 if not report.errors else 1


def cmd_init(args):
    """Initialize a new LLM Wiki project."""
    import shutil

    project_dir = Path(args.directory)
    project_dir.mkdir(parents=True, exist_ok=True)

    # Create subdirectories
    for d in ["raw", "wiki/summaries", "wiki/entities", "wiki/concepts",
              "wiki/theory", "wiki/comparisons", "output"]:
        (project_dir / d).mkdir(parents=True, exist_ok=True)

    # Copy schema.yaml
    toolkit_root = Path(__file__).resolve().parent.parent
    schema_src = toolkit_root / "schema.yaml"
    if schema_src.exists():
        shutil.copy(schema_src, project_dir / "wiki" / "schema.yaml")

    # Write index.md
    index_content = """# Wiki Index

> Auto-maintained. Updated after each ingest/query.

## Summaries

<!-- List of summary pages -->

## Entities

<!-- List of entity pages -->

## Concepts

<!-- List of concept pages -->

## Theory

<!-- List of theory pages -->

## Comparisons

<!-- List of comparison pages -->

---

*Last updated: —*
"""
    (project_dir / "wiki" / "index.md").write_text(index_content, encoding="utf-8")

    # Write log.md
    log_content = """# Operation Log

> Chronological record of all ingest/query/audit operations.

---

*Created: —*
"""
    (project_dir / "wiki" / "log.md").write_text(log_content, encoding="utf-8")

    # Write CLAUDE.md from template (always)
    template = toolkit_root / "CLAUDE.md.j2"
    if template.exists():
        claude_content = template.read_text(encoding="utf-8")
        claude_content = claude_content.replace("{{ project_name }}", args.name or project_dir.name)
        import re
        claude_content = re.sub(
            r'\{% if domain_context %\}.*?\{% endif %\}', '', claude_content, flags=re.DOTALL
        )
        (project_dir / "CLAUDE.md").write_text(claude_content, encoding="utf-8")

    # Copy agent prompt pack if requested
    if args.agent:
        prompts_dest = project_dir / ".claude" / "prompts"
        prompts_dest.mkdir(parents=True, exist_ok=True)
        prompts_src = toolkit_root / "templates" / "prompts"
        if prompts_src.exists():
            for pf in prompts_src.glob("*.md"):
                shutil.copy(pf, prompts_dest / pf.name)
        # Copy page templates
        page_dest = project_dir / ".claude" / "page_templates"
        page_dest.mkdir(parents=True, exist_ok=True)
        page_src = toolkit_root / "templates" / "page_templates"
        if page_src.exists():
            for pf in page_src.glob("*.md"):
                shutil.copy(pf, page_dest / pf.name)

    print(f"Initialized LLM Wiki project: {project_dir}")
    print(f"  raw/          — place raw Markdown here")
    print(f"  wiki/         — LLM-maintained knowledge pages")
    print(f"  wiki/schema.yaml — structure rules")
    print(f"  CLAUDE.md     — agent instructions")
    if args.agent:
        print(f"  .claude/prompts/ — agent prompt pack (8 templates)")
        print(f"  .claude/page_templates/ — page templates (5 types)")
    print(f"  output/       — task results")
    print(f"\nNext: llm-wiki audit {project_dir}/wiki")
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="LLM Wiki Toolkit — build, audit, and query LLM-native research wikis."
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # audit
    audit_parser = subparsers.add_parser("audit", help="Audit wiki structure against schema")
    audit_parser.add_argument("wiki_dir", help="Path to wiki directory")
    audit_parser.add_argument("--schema", help="Path to schema.yaml (default: wiki/schema.yaml)")
    audit_parser.add_argument("--errors-only", action="store_true", help="Show errors only")
    audit_parser.add_argument("--page", help="Audit a single page")
    audit_parser.add_argument("--format", choices=["text", "json"], default="text",
                              help="Output format (default: text)")

    # init
    init_parser = subparsers.add_parser("init", help="Initialize a new LLM Wiki project")
    init_parser.add_argument("directory", help="Project directory to create")
    init_parser.add_argument("--name", help="Project name")
    init_parser.add_argument("--agent", choices=["claude-code"], help="Include agent prompt pack for the specified platform")

    # convert
    convert_parser = subparsers.add_parser("convert", help="Convert documents to Markdown raw files")
    convert_parser.add_argument("input", help="Input file or directory")
    convert_parser.add_argument("--output", "-o", default="./raw", help="Output directory")
    convert_parser.add_argument("--format", choices=["auto", "epub", "text-pdf"], default="auto")
    convert_parser.add_argument("--recursive", "-r", action="store_true", help="Process directory recursively")

    # acquire
    acquire_parser = subparsers.add_parser("acquire", help="Acquire web/local materials")
    acquire_parser.add_argument("--recipe", required=True, help="Source recipe YAML file")
    acquire_parser.add_argument("--output", "-o", default="./raw/web", help="Output directory")

    args = parser.parse_args()

    if args.command == "audit":
        return cmd_audit(args)
    elif args.command == "init":
        return cmd_init(args)
    elif args.command == "convert":
        return cmd_convert(args)
    elif args.command == "acquire":
        return cmd_acquire(args)
    else:
        parser.print_help()
        return 0


def cmd_convert(args):
    """Convert a document to Markdown raw files."""
    from pathlib import Path
    from llm_wiki.skills.skill1_convert.base import DocumentConverter
    from llm_wiki.skills.skill1_convert.epub import EpubConverter
    from llm_wiki.skills.skill1_convert.text_pdf import TextPdfConverter

    input_path = Path(args.input)
    output_dir = Path(args.output)

    if args.recursive and input_path.is_dir():
        files = list(input_path.rglob("*"))
    else:
        files = [input_path] if input_path.is_file() else list(input_path.rglob("*"))

    converters = [EpubConverter, TextPdfConverter]
    total = 0

    for f in files:
        if not f.is_file():
            continue
        for cls in converters:
            c = cls(f, output_dir / f.stem)
            if c.detect():
                print(f"Converting: {f.name} ({cls.__name__}) ... ", end="", flush=True)
                result = c.convert()
                print(f"OK ({len(result.files_created)} files, {result.pages_processed} pages)")
                total += 1
                break

    print(f"\nConverted {total} document(s)")
    return 0


def cmd_acquire(args):
    """Acquire materials from a source recipe."""
    from pathlib import Path
    from llm_wiki.skills.skill4_acquire.fetcher import acquire_from_recipe

    recipe_path = Path(args.recipe)
    output_dir = Path(args.output)

    if not recipe_path.exists():
        print(f"Error: recipe file not found: {recipe_path}")
        return 1

    print(f"Acquiring from recipe: {recipe_path}")
    created = acquire_from_recipe(recipe_path, output_dir)
    print(f"Acquired {len(created)} file(s)")
    for f in created:
        print(f"  {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
