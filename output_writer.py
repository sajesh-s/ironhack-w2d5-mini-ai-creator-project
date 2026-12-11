"""Check the generated podcast script and save it to output/ (Step 8).

- clean_script:    removes code fences the model sometimes adds
- validate_script: format and grounding checks, returns (errors, warnings)
- save_script:     writes output/podcast_script.md (header + script), only for a valid script
- save_invalid_script: keeps a rejected script for debugging, without touching the good one
"""
import re
from datetime import datetime, timezone
from pathlib import Path

from prompt_builder import REQUIRED_PHRASE, TARGET_WORDS

SCRIPT_PATH = Path("output/podcast_script.md")
INVALID_PATH = Path("output/podcast_script_invalid.md")
CONTEXT_FILE = "output/context_sent.txt"   # named in the header as source evidence

LINE_PATTERN = re.compile(r"^HOST_(A|B): \S")
FENCE_PATTERN = re.compile(r"^```[\w-]*$")
MIN_LINES = 8
# Word count outside this range gives a warning, not a failure: spoken length is a soft target.
WORD_RANGE = (0.7, 1.3)


def _normalize(text: str) -> str:
    """Lowercase and turn curly apostrophes into straight ones, so the phrase check
    accepts both "doesn't" and "doesn’t"."""
    return text.replace("\u2019", "'").lower()


def clean_script(script: str | None) -> str:
    """Strip surrounding whitespace and any ``` code-fence lines the model wrapped around the script."""
    lines = (script or "").strip().splitlines()
    lines = [line for line in lines if not FENCE_PATTERN.match(line.strip())]
    return "\n".join(lines).strip()


def count_words(script: str) -> int:
    """Count spoken words, excluding the HOST_X: prefixes."""
    return sum(len(line.split(":", 1)[-1].split()) for line in script.splitlines() if line.strip())


def script_lines(script: str) -> list[str]:
    """Return only the spoken HOST_ lines (used by validation and later by the audio step)."""
    return [line.strip() for line in script.splitlines() if LINE_PATTERN.match(line.strip())]


def validate_script(script: str, target_words: int = TARGET_WORDS) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors mean the script does not match the requested format."""
    errors: list[str] = []
    warnings: list[str] = []

    lines = [line.strip() for line in (script or "").splitlines() if line.strip()]
    if not lines:
        return ["The script is empty."], warnings

    # Every non-empty line must start with exactly "HOST_A: " or "HOST_B: ".
    bad = [(n, line) for n, line in enumerate(lines, 1) if not LINE_PATTERN.match(line)]
    for n, line in bad[:3]:
        errors.append(f"Line {n} has no HOST_A:/HOST_B: prefix: {line[:50]!r}")
    if len(bad) > 3:
        errors.append(f"...and {len(bad) - 3} more lines without a HOST_ prefix.")

    speakers = {line[:6] for line in lines if LINE_PATTERN.match(line)}
    if speakers != {"HOST_A", "HOST_B"}:
        errors.append(f"Both hosts must speak; found only: {sorted(speakers) or 'none'}.")

    if len(lines) < MIN_LINES:
        errors.append(f"Only {len(lines)} lines; expected at least {MIN_LINES}.")

    # The grounding moment must be said by HOST_A (the explainer), not just appear anywhere.
    host_a_text = _normalize(" ".join(line for line in lines if line.startswith("HOST_A:")))
    if _normalize(REQUIRED_PHRASE) not in host_a_text:
        errors.append(f'Missing the grounding moment: no HOST_A line contains "{REQUIRED_PHRASE}".')

    # Soft checks: alternating speakers and length.
    spoken = script_lines(script)
    repeats = [n for n in range(1, len(spoken)) if spoken[n][:6] == spoken[n - 1][:6]]
    if repeats:
        warnings.append(f"Speakers do not alternate at {len(repeats)} place(s) (e.g. line {repeats[0] + 1}).")

    words = count_words(script)
    low, high = int(target_words * WORD_RANGE[0]), int(target_words * WORD_RANGE[1])
    if not low <= words <= high:
        warnings.append(f"Script has {words} words; target is about {target_words} ({low}-{high}).")

    return errors, warnings


def save_script(script: str, article: dict, model: str, path: Path = SCRIPT_PATH) -> Path:
    """Write the validated script with a metadata header to a markdown file and return its path.

    Call this only for a script that passed validate_script, so a failed run never
    overwrites the last good artifact.
    """
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    header = "\n".join([
        f"# {article.get('title', 'Untitled article')} — AI News Podcast",
        "",
        f"- **Source:** {article.get('source', 'Unknown')} — {article.get('url', '')}",
        f"- **Published:** {article.get('published_at', 'unknown')} · **Generated:** {generated}",
        f"- **Model:** {model} · **Spoken words:** {count_words(script)}",
        f"- **Context sent to the LLM:** `{CONTEXT_FILE}`",
        "",
        "## Script",
        "",
    ])
    # Blank line between turns so the markdown renders one turn per paragraph;
    # the audio step reads only HOST_ lines, so the header is never spoken.
    body = "\n\n".join(script_lines(script))

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + "\n" + body + "\n", encoding="utf-8")
    print(f"✓ Saved podcast script to: {path}")
    return path


def save_invalid_script(script: str, errors: list[str], path: Path = INVALID_PATH) -> Path:
    """Keep a rejected script (with its errors) for debugging; never touches the good script."""
    report = "# Rejected script (did not pass the format check)\n\n## Errors\n\n"
    report += "\n".join(f"- {error}" for error in errors)
    report += "\n\n## Raw model output\n\n```\n" + (script or "") + "\n```\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    print(f"✗ Rejected script kept for review at: {path}")
    return path
