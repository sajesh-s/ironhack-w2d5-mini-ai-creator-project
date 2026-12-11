"""Source loader: find one AI news article, extract its full text, save and load it.

Steps 2-3 of instructions.md.
Run on its own with:  .venv/bin/python source_loader.py
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import requests
import trafilatura
from dotenv import load_dotenv

load_dotenv()

NEWS_API_URL = "https://newsapi.org/v2/everything"
SOURCE_PATH = Path("data/source_article.json")
MIN_CHARS = 1500          # below this, the extracted text counts as "no usable text"
REQUEST_TIMEOUT = 20      # seconds

DEFAULT_QUERY = '"artificial intelligence" OR "generative AI"'
# AI-focused sites that are usually not paywalled (optional filter)
DEFAULT_DOMAINS = "techcrunch.com,theverge.com,arstechnica.com,wired.com,venturebeat.com"


def search_articles(query: str = DEFAULT_QUERY, page_size: int = 10) -> list[dict]:
    """Search NewsAPI and return candidate articles (metadata only).

    Returns a list of dicts: {"title", "source", "url", "published_at"}.
    Returns [] (and prints a clear message) if the key is missing or the call fails.
    """
    key = os.getenv("NEWS_API_KEY")
    if not key:
        print("✗ NEWS_API_KEY is missing. Set it in your environment to search for articles.")
        return []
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


def fetch_and_save(query: str = DEFAULT_QUERY) -> dict | None:
    """Try candidates in order; save the first one with at least MIN_CHARS of full text.

    Prints one line per candidate (chars | source | title), so the run shows why an article was skipped.
    Returns the saved article dict, or None if no candidate was usable.
    """
    candidates = search_articles(query)
    if not candidates:
        return None

    print(f"\nTrying candidates (need >= {MIN_CHARS} chars of full text):")
    for c in candidates:
        text = extract_full_text(c["url"])
        length = len(text) if text else 0
        status = "✓" if length >= MIN_CHARS else "✗"
        print(f"  {status} {length:>6} chars | {c['source'][:18]:18} | {c['title'][:60]}")

        if length >= MIN_CHARS:
            article = {**c, "text": text, "fetched_at": datetime.now(timezone.utc).isoformat()}
            SOURCE_PATH.parent.mkdir(exist_ok=True)
            with open(SOURCE_PATH, "w", encoding="utf-8") as f:
                json.dump(article, f, indent=2, ensure_ascii=False)
            return article

    print(f"✗ No candidate had usable full text (>= {MIN_CHARS} chars). Try again later or change the query.")
    return None


def load_source(path: Path = SOURCE_PATH) -> dict:
    """Load the saved article. app.py uses this on normal runs (reproducible).

    Raises FileNotFoundError with a clear message if the file is missing:
    the "source file is missing" error case.
    """
    if not path.exists():
        raise FileNotFoundError(f"✗ Source file not found: {path}. Run: python app.py --refresh")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    article = fetch_and_save()
    if article:
        print("\n✓ Saved:", SOURCE_PATH)
        print("  Title :", article["title"])
        print("  Source:", article["source"])
        print("  URL   :", article["url"])
        print("  Chars :", len(article["text"]))
        print("  Preview:", article["text"][:300].replace("\n", " "), "…")
