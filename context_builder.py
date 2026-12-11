"""Build and save the exact source context intended for the language model."""
import re
from pathlib import Path

from source_loader import SOURCE_PATH, load_source


# Keep the complete context, including source details, within this safety limit.
MAX_CONTEXT_CHARS = 12_000
CONTEXT_PATH = Path("output/context_sent.txt")


def _fit_paragraphs(text: str, max_chars: int) -> str:
    """Keep as many complete paragraphs as fit within the supplied character budget."""
    # Split on blank lines and discard empty chunks from repeated separators.
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    kept_paragraphs = []

    # Add each paragraph only when the whole paragraph fits in the remaining space.
    for paragraph in paragraphs:
        candidate = "\n\n".join([*kept_paragraphs, paragraph])
        if len(candidate) > max_chars:
            break
        kept_paragraphs.append(paragraph)

    return "\n\n".join(kept_paragraphs)


def build_context(
    article: dict,
    max_chars: int = MAX_CONTEXT_CHARS,
    output_path: Path = CONTEXT_PATH,
) -> str:
    """Format source metadata and cleaned article text, then save the exact context."""
    # Include identifying metadata alongside the article body sent to the model.
    header = (
        f"Title: {article.get('title', '')}\n"
        f"Source: {article.get('source', '')}\n"
        f"Date: {article.get('published_at', '')}\n"
        f"URL: {article.get('url', '')}\n\n"
        "Article:\n"
    )
    article_text = article.get("text") or ""
    if not isinstance(article_text, str):
        article_text = str(article_text)

    # Reserve space for the metadata before deciding how much article text fits.
    article_budget = max_chars - len(header)
    if article_budget < 0:
        raise ValueError("The context character limit is too small for the source metadata.")

    # Preserve complete paragraphs when the article body exceeds the safety limit.
    if len(article_text) > article_budget:
        article_text = _fit_paragraphs(article_text, article_budget)
        if not article_text:
            # The first paragraph alone is larger than the budget: never send an empty article.
            raise ValueError(
                f"✗ No complete paragraph fits the {max_chars}-character context limit. "
                "Raise MAX_CONTEXT_CHARS or check the source cleaning."
            )
        print(
            f"⚠ Article text was truncated at a paragraph boundary "
            f"to fit the {max_chars}-character context limit."
        )

    context = header + article_text
    if len(context) > max_chars:
        raise ValueError("The generated context exceeds the configured character limit.")

    # Save exactly the same string returned to callers so it can be audited later.
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(context, encoding="utf-8")
    print(f"✓ Saved source context to: {output_path}")
    print(f"Context length: {len(context)} characters")
    return context


def main() -> None:
    """Load the saved cleaned source and write its context file."""
    # Reuse source_loader validation so missing or unusable sources fail clearly.
    article = load_source()
    build_context(article)


if __name__ == "__main__":
    # Support generating the context file with `python context_builder.py`.
    main()
