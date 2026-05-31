"""Text-based PDF → Markdown converter."""

import re
from pathlib import Path

import fitz  # PyMuPDF

from .base import DocumentConverter, ConversionResult


class TextPdfConverter(DocumentConverter):
    """Convert text-based PDFs to structured Markdown."""

    def __init__(self, input_path: Path, output_dir: Path):
        super().__init__(input_path, output_dir)
        self.min_image_size = 100  # filter noise <100px

    def detect(self) -> bool:
        if self.input_path.suffix.lower() != ".pdf":
            return False
        with fitz.open(str(self.input_path)) as doc:
            total = sum(len(doc[i].get_text().strip()) for i in range(min(5, doc.page_count)))
            return total >= 100  # text-based, not image-based

    def convert(self) -> ConversionResult:
        self.result.source_format = "text_pdf"
        doc = fitz.open(str(self.input_path))
        self.result.pages_total = doc.page_count

        all_text = []
        for i in range(doc.page_count):
            page = doc[i]
            text = page.get_text("text")
            if text.strip():
                all_text.append(f"<!-- Page {i+1} -->\n\n{text.strip()}")
            # Extract non-noise images
            for img_info in page.get_images(full=True):
                try:
                    pix = fitz.Pixmap(doc, img_info[0])
                    if pix.width >= self.min_image_size and pix.height >= self.min_image_size:
                        if pix.n > 4:
                            pix = fitz.Pixmap(fitz.csRGB, pix)
                        assets = self.output_dir / "assets" / "images"
                        assets.mkdir(parents=True, exist_ok=True)
                        fname = f"page{i+1:04d}_img{self.result.images_extracted:02d}.png"
                        pix.save(str(assets / fname))
                        all_text.append(f"![Figure](assets/images/{fname})")
                        self.result.images_extracted += 1
                    pix = None
                except Exception:
                    pass
            self.result.pages_processed = i + 1

        # Save as single markdown
        body = "\n\n".join(all_text)
        fm = {
            "type": "raw_document",
            "source_file": self.input_path.name,
            "source_format": "text_pdf",
            "converter": "TextPdfConverter",
            "pages": f"1-{doc.page_count}",
            "language": "auto",
        }
        self._write_markdown(self.output_dir, "document.md", fm, body)
        self.result.files_created = [self.output_dir / "document.md"]
        self.result.chapters_detected = 1
        self.result.write_report(self.output_dir)
        doc.close()
        return self.result
