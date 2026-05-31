"""YAML frontmatter parsing for wiki pages."""

import re
from pathlib import Path
from typing import Optional


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """Parse YAML frontmatter from markdown content.

    Returns (frontmatter_dict, body_content).
    If no frontmatter found, returns ({}, content).
    """
    if not content.startswith("---"):
        return {}, content

    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}, content

    fm_text = parts[1].strip()
    body = parts[2]

    fm = {}
    for line in fm_text.split("\n"):
        line = line.strip()
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            # Parse YAML lists: [a, b, c]
            if value.startswith("[") and value.endswith("]"):
                value = [v.strip().strip('"').strip("'") for v in value[1:-1].split(",")]
            fm[key] = value

    return fm, body


def parse_frontmatter_file(path: Path) -> tuple[dict, str]:
    """Parse frontmatter from a file path."""
    content = path.read_text(encoding="utf-8")
    return parse_frontmatter(content)


def extract_sections(body: str) -> list[str]:
    """Extract section headings (## level) from body text."""
    return re.findall(r"^## (.+)$", body, re.MULTILINE)


def extract_wikilinks_from_body(body: str) -> list[str]:
    """Extract [[wikilink]] targets from body text."""
    return re.findall(r"\[\[([^\]]+)\]\]", body)


def count_chars(body: str) -> int:
    """Count body characters (excl. frontmatter and whitespace-only lines)."""
    lines = [l for l in body.split("\n") if l.strip()]
    return sum(len(l) for l in lines)
