"""Schema loader and PageType definitions."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class PageType:
    """A wiki page type specification loaded from schema.yaml."""

    name: str
    path: str
    description: str = ""
    required_frontmatter: list[str] = field(default_factory=list)
    optional_frontmatter: list[str] = field(default_factory=list)
    required_sections: list[str] = field(default_factory=list)
    optional_sections: list[str] = field(default_factory=list)
    forbidden_sections: list[str] = field(default_factory=list)
    forbidden_content: list[str] = field(default_factory=list)
    required_content: list[str] = field(default_factory=list)
    min_wikilinks: int = 0
    min_chars: int = 0
    min_examples: Optional[int] = None
    min_core_concepts: Optional[int] = None


@dataclass
class Schema:
    """Complete schema specification loaded from schema.yaml."""

    page_types: dict[str, PageType] = field(default_factory=dict)
    global_forbidden_sections: list[str] = field(default_factory=list)
    global_min_frontmatter_fields: int = 3
    audit_severity: dict = field(default_factory=dict)

    def get_type_for_path(self, rel_path: str) -> Optional[PageType]:
        """Match a wiki page path to its page type."""
        for pt in self.page_types.values():
            if rel_path.startswith(pt.path.rstrip("/") + "/") or rel_path.startswith(
                pt.path.rstrip("/")
            ):
                return pt
        return None

    def get_type_by_name(self, name: str) -> Optional[PageType]:
        return self.page_types.get(name)


def load_schema(path: Path) -> Schema:
    """Load and parse a schema.yaml file into a Schema object."""
    if not path.exists():
        raise FileNotFoundError(f"Schema file not found: {path}")

    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    schema = Schema()

    # Parse page types
    page_types_raw = raw.get("page_types", {})
    for name, spec in page_types_raw.items():
        pt = PageType(
            name=name,
            path=spec.get("path", f"{name}/"),
            description=spec.get("description", ""),
            required_frontmatter=spec.get("required_frontmatter", []),
            optional_frontmatter=spec.get("optional_frontmatter", []),
            required_sections=spec.get("required_sections", []),
            optional_sections=spec.get("optional_sections", []),
            forbidden_sections=spec.get("forbidden_sections", []),
            forbidden_content=spec.get("forbidden_content", []),
            required_content=spec.get("required_content", []),
            min_wikilinks=spec.get("min_wikilinks", 0),
            min_chars=spec.get("min_chars", 0),
            min_examples=spec.get("min_examples"),
            min_core_concepts=spec.get("min_core_concepts"),
        )
        schema.page_types[name] = pt

    # Parse global rules
    global_raw = raw.get("global", {})
    schema.global_forbidden_sections = global_raw.get("forbidden_sections", [])
    schema.global_min_frontmatter_fields = global_raw.get("min_frontmatter_fields", 3)

    # Parse audit severity
    schema.audit_severity = raw.get("audit", {})

    return schema
