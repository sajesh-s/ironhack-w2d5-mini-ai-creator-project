"""Source loader: find one AI news article, extract its full text, save and load it.

Steps 2-4 of instructions.md.
Run on its own with:  .venv/bin/python source_loader.py
"""
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import requests
import trafilatura
from dotenv import load_dotenv

# Load local environment variables so API credentials can come from a .env file.
load_dotenv()

# Keep API, output, and article-size settings together for easy configuration.
NEWS_API_URL = "https://newsapi.org/v2/everything"
SOURCE_PATH = Path("data/source_article.json")
MIN_CHARS = 1500          # below this, the extracted text counts as "no usable text"
MIN_LINE_CHARS = 20       # shorter lines are usually extraction leftovers or page chrome
REQUEST_TIMEOUT = 20      # seconds

DEFAULT_QUERY = '"artificial intelligence" OR "generative AI"'
# AI-focused sites that are usually not paywalled (optional filter)
DEFAULT_DOMAINS = "techcrunch.com,theverge.com,arstechnica.com,wired.com,venturebeat.com"

# These patterns identify common page chrome that can leak into extracted text.
_BOILERPLATE_PATTERNS = (
    re.compile(r"^(?:advertisement|sponsored content)\b.*$", re.IGNORECASE),
    re.compile(r"^(?:subscribe|sign\s+up)\b.*$", re.IGNORECASE),
    re.compile(
        r"^(?:this (?:site|website) uses cookies|we use cookies|by continuing.*cookies|"
        r"your privacy.*cookies|this page uses cookies)\b.*$",
        re.IGNORECASE,
    ),
    re.compile(r"^(?:accept(?: all)? cookies|cookie settings|manage cookies)\b.*$", re.IGNORECASE),
)


def search_articles(query: str = DEFAULT_QUERY, page_size: int = 10) -> list[dict]:
    """Search NewsAPI and return candidate articles (metadata only).

    Returns a list of dicts: {"title", "source", "url", "published_at"}.
    Returns [] (and prints a clear message) if the key is missing or the call fails.
    """
    # Stop before making a request when no credential is configured.
    key = os.getenv("NEWS_API_KEY")
    if not key:
        print("✗ NEWS_API_KEY is missing. Set it in your environment to search for articles.")
        return []
    # Request only recent English articles and limit the search to relevant sites.
    params = {
        "q": query,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": page_size,
        "searchIn": "title,description",
        "domains": DEFAULT_DOMAINS,
    }
    # Key goes in a header, not the URL, so error messages never contain it
    try:
        response = requests.get(
            NEWS_API_URL,
            headers={"X-Api-Key": key},
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"✗ NewsAPI request failed: {e}")
        return []

    # API-level error: HTTP 200 but status != "ok"
    if data.get("status") != "ok":
        print(f"✗ NewsAPI error: {data.get('message', 'unknown error')}")
        return []

    # `or` turns JSON nulls into safe defaults
    # Keep only usable URLs and normalize optional NewsAPI fields.
    articles = []
    for a in data.get("articles") or []:
        url = a.get("url") or ""
        if not url:
            continue
        articles.append({
            "title": a.get("title") or "",
            "source": (a.get("source") or {}).get("name") or "Unknown",
            "url": url,
            "published_at": a.get("publishedAt") or "",
        })

    print(f"✓ NewsAPI returned {len(articles)} candidate articles")
    return articles


def extract_full_text(url: str) -> str | None:
    """Download the article page and return its main text, or None if blocked or empty."""
    html = trafilatura.fetch_url(url)  # None if the site blocks us or the download fails
    if not html:
        return None
    return trafilatura.extract(html)   # None if no article body was found


def clean_source_text(text: str | None) -> str:
    """Normalize extracted article text and remove common page boilerplate."""
    # Build clean paragraphs from non-empty, non-boilerplate lines.
    paragraphs = []
    current_lines = []

    def finish_paragraph():
        """Join the current paragraph and clear its buffered lines."""
        if current_lines:
            paragraphs.append(" ".join(current_lines))
            current_lines.clear()

    # Normalize each extracted line; Trafilatura commonly uses one newline per paragraph.
    for raw_line in (text or "").splitlines():
        line = re.sub(r"\s+", " ", raw_line).strip()
        if not line:
            finish_paragraph()
            continue
        if any(pattern.match(line) for pattern in _BOILERPLATE_PATTERNS):
            continue
        if len(line) < MIN_LINE_CHARS:
            continue
        current_lines.append(line)
        finish_paragraph()

    finish_paragraph()
    return "\n\n".join(paragraphs)


def clean_title(title: str, source: str) -> str:
    """Strip a trailing publisher suffix such as ' | TechCrunch' from the title."""
    title = (title or "").strip()
    if " | " in title:
        head, _, tail = title.rpartition(" | ")
        if source and tail.strip().lower() == source.strip().lower():
            return head.strip()
    return title


def _print_inspection_summary(article: dict, text: str, stage: str) -> None:
    """Print the requested source details and text size for one inspection stage."""
    # Count non-empty lines as paragraphs: raw Trafilatura text uses one newline per
    # paragraph, cleaned text uses blank lines, so this counts both the same way.
    paragraphs = [line for line in text.splitlines() if line.strip()]
    print(f"{stage} source:")
    print(f"  Title      : {article.get('title', '')}")
    print(f"  Source     : {article.get('source', '')}")
    print(f"  URL        : {article.get('url', '')}")
    print(f"  Characters : {len(text)}")
    print(f"  Words      : {len(text.split())}")
    print(f"  Paragraphs : {len(paragraphs)}")


def inspect_and_clean_source(article: dict, min_chars: int | None = None) -> dict:
    """Print before/after summaries, clean the text, and reject unusable sources."""
    # Convert missing or non-string text to a safe string for inspection.
    raw_text = article.get("text") or ""
    if not isinstance(raw_text, str):
        raw_text = str(raw_text)

    # Show the original source, then clean and report the resulting text.
    _print_inspection_summary(article, raw_text, "Before cleaning")
    cleaned_text = clean_source_text(raw_text)
    cleaned_title = clean_title(article.get("title", ""), article.get("source", ""))
    _print_inspection_summary({**article, "title": cleaned_title}, cleaned_text, "After cleaning")

    # Reject a source that becomes too short after removing extraction noise.
    minimum = MIN_CHARS if min_chars is None else min_chars
    if len(cleaned_text) < minimum:
        raise ValueError(
            f"✗ Source has no usable text ({len(cleaned_text)} chars). Try --refresh."
        )

    # Return a copy so callers can still inspect the original loaded record.
    cleaned_article = dict(article)
    cleaned_article["title"] = cleaned_title
    cleaned_article["text"] = cleaned_text
    return cleaned_article


def fetch_and_save(query: str = DEFAULT_QUERY, path: Path | None = None) -> dict | None:
    """Try candidates in order; save the first one with at least MIN_CHARS of full text.

    `path` defaults to SOURCE_PATH; the UI passes its own path so it never replaces the
    committed source article.

    Prints one line per candidate (chars | source | title), so the run shows why an article was skipped.
    Returns the saved article dict, or None if no candidate was usable.
    """
    # Search once, then try candidates in order until one has enough full text.
    candidates = search_articles(query)
    if not candidates:
        return None

    print(f"\nTrying candidates (need >= {MIN_CHARS} chars of full text):")
    for c in candidates:
        # Report each extraction attempt so skipped pages are visible.
        text = extract_full_text(c["url"])
        # Judge the CLEANED length, the same check load_source() applies later, so a
        # refresh never overwrites a good saved article with one that will be rejected.
        length = len(clean_source_text(text)) if text else 0
        status = "✓" if length >= MIN_CHARS else "✗"
        print(f"  {status} {length:>6} chars (cleaned) | {c['source'][:18]:18} | {c['title'][:60]}")

        if length >= MIN_CHARS:
            # Save the first usable article with an ISO-formatted retrieval time.
            article = {**c, "text": text, "fetched_at": datetime.now(timezone.utc).isoformat()}
            target = path or SOURCE_PATH
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "w", encoding="utf-8") as f:
                json.dump(article, f, indent=2, ensure_ascii=False)
            return article

    print(f"✗ No candidate had usable full text (>= {MIN_CHARS} chars). Try again later or change the query.")
    return None


def load_source(path: Path = SOURCE_PATH, min_chars: int | None = None) -> dict:
    """Load the saved article. app.py uses this on normal runs (reproducible).

    The returned article has been inspected and cleaned. Raises a clear error if
    the file is missing or its cleaned text is too short to use.
    """
    # Give callers a direct recovery hint when the reproducible source is absent.
    if not path.exists():
        raise FileNotFoundError(f"✗ Source file not found: {path}. Run: python app.py --refresh")
    # Decode the saved JSON and return its inspected, cleaned form.
    try:
        with open(path, encoding="utf-8") as f:
            article = json.load(f)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"✗ Source file is corrupt ({path}: {error}). Run: python app.py --refresh"
        ) from error
    if not isinstance(article, dict):
        raise ValueError(f"✗ Source file has an unexpected format: {path}. Run: python app.py --refresh")
    return inspect_and_clean_source(article, min_chars=min_chars)


if __name__ == "__main__":
    # Default: load the SAVED article (reproducible, no network, no overwrite).
    # Only `--refresh` fetches a new article and replaces data/source_article.json.
    import argparse

    parser = argparse.ArgumentParser(description="Load (or refresh) the source article.")
    parser.add_argument("--refresh", action="store_true",
                        help="fetch a new article from NewsAPI and overwrite the saved one")
    args = parser.parse_args()

    if args.refresh and not fetch_and_save():
        raise SystemExit(1)

    # Convert expected source errors into concise command-line messages.
    try:
        article = load_source()
    except (FileNotFoundError, ValueError) as error:
        print(error)
        raise SystemExit(1)

    print("\n✓ Source ready:", SOURCE_PATH)
    print("  Title :", article["title"])
    print("  Source:", article["source"])
    print("  URL   :", article["url"])
    print("  Chars :", len(article["text"]))
    print("  Preview:", article["text"][:300].replace("\n", " "), "…")
