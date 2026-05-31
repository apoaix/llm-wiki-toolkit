"""Wikipedia API fetcher for cold-start acquisition."""

import time
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import requests


WIKI_API = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "LLMWikiToolkit/0.1"


def fetch_wikipedia_page(
    title: str,
    lang: str = "en",
    session: requests.Session | None = None,
) -> dict | None:
    """Fetch a single Wikipedia page extract via the API."""
    s = session or requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})

    params = {
        "action": "query",
        "format": "json",
        "titles": title,
        "prop": "extracts",
        "explaintext": True,
        "exsectionformat": "wiki",
        "exlimit": 1,
    }
    try:
        r = s.get(WIKI_API, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        pages = data.get("query", {}).get("pages", {})
        for pid, page in pages.items():
            if pid == "-1":
                return None
            return {
                "page_id": pid,
                "title": page.get("title", title),
                "extract": page.get("extract", ""),
                "lang": lang,
            }
    except Exception as e:
        import sys
        print(f"  [WARN] fetch_wikipedia_page failed for '{title}': {e}", file=sys.stderr)
        return None


def save_wikipedia_page(
    output_dir: Path,
    category: str,
    result: dict,
    title: str,
) -> Path:
    """Save a fetched Wikipedia page as Markdown with source metadata."""
    cat_dir = output_dir / category
    cat_dir.mkdir(parents=True, exist_ok=True)

    safe_name = title.replace(" ", "_").replace("/", "_")[:80]
    filepath = cat_dir / f"{safe_name}.md"

    url_title = quote(result["title"].replace(" ", "_"))
    url = f"https://{result['lang']}.wikipedia.org/wiki/{url_title}"

    content = f"""---
type: raw_document
source_type: web
source_url: "{url}"
wikipedia_page_id: {result['page_id']}
language: {result['lang']}
category: {category}
reliability: tertiary
retrieved_at: "{datetime.now().strftime('%Y-%m-%d')}"
---

# {result['title']}

{result['extract']}
"""
    filepath.write_text(content, encoding="utf-8")
    return filepath


def acquire_from_recipe(recipe_path: Path, output_dir: Path, delay: float = 0.5) -> list[Path]:
    """Execute a source recipe file and acquire all specified sources."""
    import yaml

    recipe = yaml.safe_load(recipe_path.read_text(encoding="utf-8"))
    session = requests.Session()
    created = []

    for source in recipe.get("sources", []):
        stype = source.get("type", "")

        if stype == "wikipedia":
            for page_title in source.get("pages", []):
                # Skip if already exists
                safe = page_title.replace(" ", "_")[:80]
                if (output_dir / source.get("name", "wiki") / f"{safe}.md").exists():
                    continue
                result = fetch_wikipedia_page(page_title, source.get("lang", "en"), session)
                if result and result["extract"]:
                    path = save_wikipedia_page(
                        output_dir, source.get("name", "wikipedia"), result, page_title
                    )
                    created.append(path)
                time.sleep(delay)

        elif stype == "urls":
            # Placeholder for future web page scraping support
            pass

        elif stype == "local":
            local_path = Path(source.get("path", ""))
            if local_path.exists():
                for f in local_path.rglob("*.md"):
                    dest = output_dir / source.get("name", "local") / f.name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
                    created.append(dest)

    return created
