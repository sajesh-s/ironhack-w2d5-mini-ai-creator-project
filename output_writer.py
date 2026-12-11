"""Check the generated podcast script against the requested format (Step 8).

Saving the script to output/ is the other half of Step 8; it is not written yet.
"""
import re

from prompt_builder import REQUIRED_PHRASE, TARGET_WORDS

LINE_PATTERN = re.compile(r"^HOST_(A|B): \S")
MIN_LINES = 8
# Word count outside this range gives a warning, not a failure: spoken length is a soft target.
WORD_RANGE = (0.7, 1.3)


def _normalize(text: str) -> str:
    """Lowercase and turn curly apostrophes into straight ones, so the phrase check
    accepts both "doesn't" and "doesn’t"."""
    return text.replace("\u2019", "'").lower()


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

    # The grounding moment must actually appear in the script.
    if _normalize(REQUIRED_PHRASE) not in _normalize(script):
        errors.append(f'Missing the grounding moment: no line contains "{REQUIRED_PHRASE}".')

    words = count_words(script)
    low, high = int(target_words * WORD_RANGE[0]), int(target_words * WORD_RANGE[1])
    if not low <= words <= high:
        warnings.append(f"Script has {words} words; target is about {target_words} ({low}-{high}).")

    return errors, warnings


def count_words(script: str) -> int:
    """Count spoken words, excluding the HOST_X: prefixes."""
    return sum(len(line.split(":", 1)[-1].split()) for line in script.splitlines() if line.strip())
