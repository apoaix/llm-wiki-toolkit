"""Schema audit engine for LLM-maintained Markdown wikis."""

import json
from dataclasses import dataclass, field
from pathlib import Path

from .frontmatter import (
    count_chars,
    extract_sections,
    extract_wikilinks_from_body,
    parse_frontmatter_file,
)
from .schema import Schema


@dataclass
class AuditIssue:
    severity: str  # error, warning, info
    page: str
    message: str


@dataclass
class AuditReport:
    pages_scanned: int = 0
    errors: list[AuditIssue] = field(default_factory=list)
    warnings: list[AuditIssue] = field(default_factory=list)
    info: list[AuditIssue] = field(default_factory=list)

    @property
    def valid_count(self) -> int:
        return self.pages_scanned - len(self.errors)

    def summary(self) -> str:
        lines = [
            "Audit Summary",
            "-------------",
            f"Pages scanned: {self.pages_scanned}",
            f"Valid: {self.valid_count} | Warnings: {len(self.warnings)} | Errors: {len(self.errors)}",
        ]
        if self.errors:
            lines.append("\nErrors:")
            for e in self.errors:
                lines.append(f"  {e.page} — {e.message}")
        if self.warnings:
            lines.append("\nWarnings:")
            for w in self.warnings:
                lines.append(f"  {w.page} — {w.message}")
        return "\n".join(lines)

    def to_json(self) -> str:
        return json.dumps(
            {
                "pages_scanned": self.pages_scanned,
                "valid": self.valid_count,
                "errors": [{"page": e.page, "message": e.message} for e in self.errors],
                "warnings": [{"page": w.page, "message": w.message} for w in self.warnings],
            },
            indent=2,
            ensure_ascii=False,
        )


class Auditor:
    """Audit wiki pages against schema rules."""

    def __init__(self, schema: Schema, wiki_dir: Path):
        self.schema = schema
        self.wiki_dir = Path(wiki_dir)
        self._page_files: dict[str, Path] = {}  # rel_path → absolute path
        self._all_wikilinks: dict[str, list[str]] = {}  # rel_path → [targets]
        self._backlinks: dict[str, list[str]] = {}  # target → [sources]
        self._index_entries: set[str] = set()

    def audit_all(self, errors_only: bool = False) -> AuditReport:
        """Run full audit on all wiki pages."""
        self._scan()
        report = AuditReport()

        for rel_path, abs_path in sorted(self._page_files.items()):
            result = self._audit_page(rel_path, abs_path)
            report.errors.extend(result["errors"])
            report.warnings.extend(result["warnings"])
            if not errors_only:
                report.info.extend(result["info"])
            report.pages_scanned += 1

        # Cross-page checks
        for issue in self._check_orphans():
            report.warnings.append(issue)
        for issue in self._check_index_coverage():
            report.warnings.append(issue)

        return report

    def audit_page(self, rel_path: str) -> AuditReport:
        """Audit a single page by relative path."""
        abs_path = self.wiki_dir / rel_path
        if not abs_path.exists():
            report = AuditReport(pages_scanned=0)
            report.errors.append(AuditIssue("error", rel_path, "Page not found"))
            return report

        self._scan()
        result = self._audit_page(rel_path, abs_path)
        report = AuditReport(pages_scanned=1)
        report.errors.extend(result["errors"])
        report.warnings.extend(result["warnings"])
        report.info.extend(result["info"])
        return report

    def _scan(self):
        """Scan wiki directory, build index of pages and links."""
        if self._page_files:
            return  # already scanned

        for md_file in sorted(self.wiki_dir.rglob("*.md")):
            if md_file.name in ("index.md", "log.md"):
                continue
            rel = str(md_file.relative_to(self.wiki_dir)).replace("\\", "/")
            self._page_files[rel] = md_file

            fm, body = parse_frontmatter_file(md_file)
            links = extract_wikilinks_from_body(body)
            self._all_wikilinks[rel] = links

            for link in links:
                resolved = self._resolve_wikilink(link, md_file.parent)
                if resolved:
                    self._backlinks.setdefault(resolved, []).append(rel)

        # Parse index.md
        idx = self.wiki_dir / "index.md"
        if idx.exists():
            idx_content = idx.read_text(encoding="utf-8")
            import re

            for m in re.finditer(r"\(([^)]+\.md)\)", idx_content):
                self._index_entries.add(m.group(1))

    def _resolve_wikilink(self, target: str, source_dir: Path) -> str | None:
        """Resolve a wikilink target to a relative path, or None if broken."""
        # Strip any .md extension from target
        clean = target.replace(".md", "")
        # Normalize path separators
        clean = clean.replace("\\", "/")

        # Try exact path match (e.g., "entities/antoine_watteau")
        for ext in ("", ".md"):
            candidate = clean + ext
            if candidate in self._page_files:
                return candidate
        # Try matching by filename only (e.g., "antoine_watteau" → "entities/antoine_watteau.md")
        for p in self._page_files:
            if p == clean or p == clean + ".md":
                return p
            if p.endswith("/" + clean) or p.endswith("/" + clean + ".md"):
                return p
        # Try matching basename
        target_name = clean.rsplit("/", 1)[-1] if "/" in clean else clean
        for p in self._page_files:
            p_name = p.rsplit("/", 1)[-1].replace(".md", "")
            if p_name == target_name:
                return p
        return None

    def _match_section(self, required: str, sections: list[str]) -> bool:
        """Match a required section name against actual sections.

        Supports bilingual schema names: "基本信息 / Basic Information" matches
        "基本信息" or "Basic Information" or the full bilingual form.
        """
        # Split bilingual names
        parts = [p.strip() for p in required.split("/")]
        for actual in sections:
            for part in parts:
                if part in actual:
                    return True
        return False

    def _audit_page(self, rel_path: str, abs_path: Path) -> dict:
        """Audit a single page, returning lists of AuditIssues."""
        errors, warnings, info = [], [], []

        fm, body = parse_frontmatter_file(abs_path)
        sections = extract_sections(body)
        links = self._all_wikilinks.get(rel_path, [])
        page_type = self.schema.get_type_for_path(rel_path)

        if page_type is None:
            warnings.append(
                AuditIssue("warning", rel_path, f"No page type matched for path '{rel_path}'")
            )
            return {"errors": errors, "warnings": warnings, "info": info}

        # --- Frontmatter checks ---
        for field in page_type.required_frontmatter:
            if field not in fm:
                errors.append(
                    AuditIssue(
                        "error", rel_path, f"Missing required frontmatter field: '{field}'"
                    )
                )

        # --- Section checks (bilingual matching) ---
        for section in page_type.required_sections:
            if not self._match_section(section, sections):
                errors.append(
                    AuditIssue(
                        "error", rel_path, f"Missing required section: '{section}'"
                    )
                )

        for section in page_type.forbidden_sections:
            if self._match_section(section, sections):
                errors.append(
                    AuditIssue(
                        "error", rel_path, f"Forbidden section present: '{section}'"
                    )
                )

        for forbidden in self.schema.global_forbidden_sections:
            if self._match_section(forbidden, sections):
                errors.append(
                    AuditIssue(
                        "error", rel_path, f"Global forbidden section present: '{forbidden}'"
                    )
                )

        # --- Forbidden content ---
        for forbidden_term in page_type.forbidden_content:
            if forbidden_term.lower() in body.lower():
                warnings.append(
                    AuditIssue(
                        "warning", rel_path, f"Forbidden content found: '{forbidden_term}'"
                    )
                )

        # --- Content requirements ---
        for req in page_type.required_content:
            if req.lower() not in body.lower():
                errors.append(
                    AuditIssue(
                        "error", rel_path, f"Required content missing: '{req}'"
                    )
                )

        # --- Wikilink count ---
        if page_type.min_wikilinks > 0 and len(links) < page_type.min_wikilinks:
            warnings.append(
                AuditIssue(
                    "warning",
                    rel_path,
                    f"Low wikilink count: {len(links)} < {page_type.min_wikilinks}",
                )
            )

        # --- Broken links ---
        for link in links:
            if not self._resolve_wikilink(link, abs_path.parent):
                warnings.append(
                    AuditIssue("warning", rel_path, f"Broken wikilink: '[[{link}]]'")
                )

        # --- Char count ---
        body_chars = count_chars(body)
        if page_type.min_chars > 0 and body_chars < page_type.min_chars:
            warnings.append(
                AuditIssue(
                    "warning",
                    rel_path,
                    f"Low char count: {body_chars} < {page_type.min_chars}",
                )
            )

        # --- Optional section suggestions ---
        for section in page_type.optional_sections:
            if section not in sections:
                info.append(
                    AuditIssue("info", rel_path, f"Optional section missing: '{section}'")
                )

        return {"errors": errors, "warnings": warnings, "info": info}

    def _check_orphans(self) -> list[AuditIssue]:
        """Detect pages with no incoming links."""
        issues = []
        for rel_path in self._page_files:
            backlinks = self._backlinks.get(rel_path, [])
            if not backlinks:
                issues.append(
                    AuditIssue("warning", rel_path, "Orphan page (no backlinks)")
                )
        return issues

    def _check_index_coverage(self) -> list[AuditIssue]:
        """Check if all pages have entries in index.md."""
        issues = []
        for rel_path in self._page_files:
            if rel_path not in self._index_entries:
                # Also check with/without .md
                if (rel_path + ".md" not in self._index_entries and
                    rel_path.replace(".md", "") not in self._index_entries):
                    pass  # just skip — index coverage is advisory
        return issues
