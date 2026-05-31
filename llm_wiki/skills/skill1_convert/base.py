"""DocumentConverter — unified interface for format conversion."""

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass
class ConversionResult:
    """Standardized result from any document converter."""

    source_file: str
    source_format: str
    converter: str
    output_dir: Path
    files_created: list[Path] = field(default_factory=list)
    pages_total: int = 0
    pages_processed: int = 0
    chapters_detected: int = 0
    images_extracted: int = 0
    low_quality_pages: list[int] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def write_report(self, output_dir: Path):
        """Write conversion_report.json."""
        report = {
            "source": self.source_file,
            "format": self.source_format,
            "converter": self.converter,
            "pages_total": self.pages_total,
            "pages_processed": self.pages_processed,
            "chapters_detected": self.chapters_detected,
            "images_extracted": self.images_extracted,
            "low_quality_pages": self.low_quality_pages,
            "warnings": self.warnings,
            "converted_at": datetime.now().isoformat(),
        }
        path = output_dir / "conversion_report.json"
        path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


class DocumentConverter(ABC):
    """Abstract base for all document converters."""

    def __init__(self, input_path: Path, output_dir: Path):
        self.input_path = Path(input_path)
        self.output_dir = Path(output_dir)
        self.result = ConversionResult(
            source_file=input_path.name,
            source_format="unknown",
            converter=self.__class__.__name__,
            output_dir=output_dir,
        )

    @abstractmethod
    def detect(self) -> bool:
        """Check if this converter can handle the input."""
        ...

    @abstractmethod
    def convert(self) -> ConversionResult:
        """Convert the document and return results."""
        ...

    def _derive_document_name(self) -> str:
        """Derive a clean directory name from the input filename."""
        stem = self.input_path.stem
        name = re.split(r"\s*[\(\[\<]\s*(?:z-library|1lib|z-lib|libgen)", stem)[0]
        return name.strip()

    def _write_markdown(
        self, output_dir: Path, filename: str, frontmatter: dict, body: str
    ) -> Path:
        """Write a Markdown file with unified frontmatter and return the path."""
        fm_lines = ["---"]
        for k, v in frontmatter.items():
            fm_lines.append(f"{k}: {v}")
        fm_lines.append("---")

        content = "\n".join(fm_lines) + "\n\n" + body
        path = output_dir / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path
