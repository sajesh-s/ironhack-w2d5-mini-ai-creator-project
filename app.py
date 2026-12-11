"""AI News Podcast Creator: the single entry point (Step 9).

Turns one AI news article into a two-host podcast script for bootcamp students
learning AI, grounded only in that article, plus an optional two-voice MP3.

Usage:
    python app.py                 # use the saved article in data/ (reproducible)
    python app.py --refresh       # fetch a new article from NewsAPI first
    python app.py --no-audio      # script only, skip the MP3
    python app.py --show-prompt   # also print the full prompt sent to the LLM
"""
import argparse

from audio import make_podcast_audio
from context_builder import build_context
from llm_client import MODEL, generate_valid_script
from output_writer import save_script
from prompt_builder import build_prompt, print_prompt
from source_loader import SOURCE_PATH, fetch_and_save, load_source

TITLE = "AI News Podcast Creator"
PURPOSE = "One AI news article → a source-grounded two-host podcast for bootcamp students learning AI."


def stage(n: int, total: int, text: str) -> None:
    """Print a numbered stage header so each step of the pipeline is easy to follow."""
    print(f"\n[{n}/{total}] {text}")


def run(refresh: bool = False, audio: bool = True, show_prompt: bool = False) -> int:
    """Run the whole pipeline. Returns a process exit code (0 = success)."""
    total = 7 if audio else 6
    print("=" * 70)
    print(f"{TITLE}\n{PURPOSE}")
    print("=" * 70)

    # 1. Source: fetch only when asked, otherwise reuse the saved article.
    stage(1, total, "Getting the source article")
    if refresh:
        if not fetch_and_save():
            print("✗ Could not fetch a usable article. Your previously saved article (if any) is unchanged.")
            return 1
    else:
        print(f"Using the saved article: {SOURCE_PATH} (run with --refresh for a new one)")

    # 2. Inspect and clean; stops with a clear message if the file is missing, corrupt or too short.
    stage(2, total, "Inspecting and cleaning the source")
    try:
        article = load_source()
    except (FileNotFoundError, ValueError) as error:
        print(error)
        return 1

    # 3. Context: direct injection of the whole cleaned article; the same string is saved as evidence.
    stage(3, total, "Selecting the context for the LLM (direct injection)")
    try:
        context = build_context(article)
    except ValueError as error:
        print(error)
        return 1
    print("Context preview:")
    print("  " + context[:400].replace("\n", "\n  ") + " …")

    # 4. Prompt: role, audience, grounding rules, format, and the source between markers.
    stage(4, total, "Building the prompt")
    messages = build_prompt(context)
    print(f"System message: {len(messages[0]['content'])} chars · "
          f"user message (task + source): {len(messages[1]['content'])} chars")
    if show_prompt:
        print_prompt(messages)

    # 5. LLM call, format check, and one automatic retry if the format is wrong.
    stage(5, total, f"Generating the podcast script with {MODEL}")
    script = generate_valid_script(messages)
    if script is None:
        print("✗ No valid script was produced. The previously saved script (if any) is unchanged.")
        return 1

    # 6. Save the validated script with a metadata header.
    stage(6, total, "Saving the script")
    script_path = save_script(script, article, MODEL)
    print("\n" + script + "\n")

    # 7. Optional audio: a failure here never affects the saved script.
    if audio:
        stage(7, total, "Generating the two-voice audio (optional)")
        if make_podcast_audio(script_path=script_path) is None:
            print("⚠ Audio was not created, but the script was saved successfully.")

    print("\n✓ Done.")
    print(f"  Script : {script_path}")
    print("  Context: output/context_sent.txt")
    if audio:
        print("  Audio  : output/podcast.mp3")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description=PURPOSE)
    parser.add_argument("--refresh", action="store_true",
                        help="fetch a new article from NewsAPI (replaces data/source_article.json)")
    parser.add_argument("--no-audio", action="store_true", help="skip the MP3 step")
    parser.add_argument("--show-prompt", action="store_true", help="print the full prompt sent to the LLM")
    args = parser.parse_args()
    raise SystemExit(run(refresh=args.refresh, audio=not args.no_audio, show_prompt=args.show_prompt))


if __name__ == "__main__":
    main()
