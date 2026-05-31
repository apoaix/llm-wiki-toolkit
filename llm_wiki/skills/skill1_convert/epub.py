"""EPUB → Markdown converter."""

import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from pathlib import Path

from .base import DocumentConverter, ConversionResult


class EpubConverter(DocumentConverter):
    """Convert EPUB 2.0/3.0 files to structured Markdown."""

    def detect(self) -> bool:
        return self.input_path.suffix.lower() == ".epub"

    def convert(self) -> ConversionResult:
        self.result.source_format = "epub"
        book = epub.read_epub(str(self.input_path))

        # Extract images
        image_map = {}
        for item in book.get_items_of_type(ebooklib.ITEM_IMAGE):
            try:
                data = item.get_content()
                fname = Path(item.get_name()).name
                assets = self.output_dir / "assets" / "images"
                assets.mkdir(parents=True, exist_ok=True)
                (assets / fname).write_bytes(data)
                image_map[item.get_name()] = f"assets/images/{fname}"
                self.result.images_extracted += 1
            except Exception:
                pass

        # Process spine items
        spine_ids = [idref for idref, _ in book.spine]
        created = []
        for idx, idref in enumerate(spine_ids):
            try:
                item = book.get_item_with_id(idref)
                if not item:
                    continue
                content = item.get_content().decode("utf-8")
                soup = BeautifulSoup(content, "html.parser")

                # Rewrite image src
                for img in soup.find_all("img"):
                    src = img.get("src", "")
                    for epub_path, local_path in image_map.items():
                        if Path(src).name == Path(epub_path).name:
                            img["src"] = local_path
                            break

                body = soup.find("body") or soup
                markdown = md(str(body), heading_style="atx", strip=["script", "style"])
                if not markdown or len(markdown.strip()) < 50:
                    continue

                fm = {
                    "type": "raw_document",
                    "source_file": self.input_path.name,
                    "source_format": "epub",
                    "converter": "EpubConverter",
                    "chapter_index": idx,
                }
                filename = f"{idx:02d}_chapter.md"
                self._write_markdown(self.output_dir, filename, fm, markdown)
                created.append(self.output_dir / filename)
            except Exception:
                continue

        self.result.files_created = created
        self.result.chapters_detected = len(created)
        self.result.write_report(self.output_dir)
        return self.result
