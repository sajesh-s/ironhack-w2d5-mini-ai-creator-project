"""Demo UI for the AI News Podcast Creator (optional feature: a richer Gradio interface).

Three buttons, one per stage of the pipeline:
  1. Get news article   → fetch (or load) one AI article and show it, cleaned and formatted
  2. Generate script    → build the context and prompt, call the LLM, show the prompt and the script
  3. Generate podcast   → turn the script into a two-voice MP3 and play it in the page

It reuses the same modules as app.py. Everything the UI creates goes to output/ui/
(ignored by git), so the committed source, script and MP3 are never overwritten.

Run:  python ui.py      then open http://127.0.0.1:7860
"""
import contextlib
import io
import re
from datetime import datetime
from pathlib import Path

import gradio as gr

from audio import TTS_MODEL, VOICES, make_podcast_audio
from context_builder import build_context
from llm_client import MODEL, generate_valid_script
from output_writer import count_words, save_script, script_lines
from prompt_builder import build_prompt
from source_loader import SOURCE_PATH, fetch_and_save, load_source

UI_DIR = Path("output/ui")
UI_SOURCE = UI_DIR / "source_article.json"
UI_CONTEXT = UI_DIR / "context_sent.txt"
UI_SCRIPT = UI_DIR / "podcast_script.md"

LATEST = "Latest AI article from NewsAPI"
SAVED = "Saved article (data/source_article.json)"
HOST_LABELS = {"HOST_A": "🎙️ **Host A**", "HOST_B": "🙋 **Host B**"}


def run_captured(func, *args, **kwargs):
    """Run a pipeline function and capture what it prints, so the UI can show the same log as app.py."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        try:
            result = func(*args, **kwargs)
        except (FileNotFoundError, ValueError) as error:
            print(error)
            result = None
    return result, buffer.getvalue().strip()


def format_article(article: dict) -> str:
    """Article as readable markdown: title, metadata, size, then the cleaned paragraphs."""
    text = article.get("text", "")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    published = (article.get("published_at") or "")[:10]
    return "\n".join([
        f"## {article.get('title', 'Untitled')}",
        f"**{article.get('source', 'Unknown')}** · published {published} · [read the original]({article.get('url', '')})",
        "",
        f"`{len(text):,} characters` · `{len(text.split()):,} words` · `{len(paragraphs)} paragraphs` (after cleaning)",
        "",
        "---",
        "",
        *[f"{p}\n" for p in paragraphs],
    ])


def format_script(script: str) -> str:
    """Script as a readable conversation; the grounding moment is highlighted."""
    turns = []
    for line in script_lines(script):
        speaker, text = line.split(":", 1)
        text = text.strip()
        if "doesn't say" in text.replace("’", "'").lower():
            text = f"{text}  \n<sub>✅ *Grounding moment: the host says when the article lacks the answer.*</sub>"
        turns.append(f"{HOST_LABELS.get(speaker, speaker)}: {text}")
    return "\n\n".join(turns)


def format_prompt(messages: list[dict]) -> str:
    """Both prompt messages as plain text for the code view."""
    return "\n\n".join(f"===== {m['role'].upper()} MESSAGE =====\n{m['content']}" for m in messages)


# ----- Button handlers --------------------------------------------------------------------

def get_article(mode: str):
    """Step 1: fetch a new article (or load the saved one), then inspect and clean it."""
    log_parts = []
    if mode == LATEST:
        fetched, log = run_captured(fetch_and_save, path=UI_SOURCE)
        log_parts.append(log)
        if not fetched:
            return ("### ✗ Could not get a usable article\nSee the run log below.",
                    "\n".join(log_parts), None, gr.update(interactive=False), gr.update(interactive=False))
        source_path = UI_SOURCE
    else:
        source_path = SOURCE_PATH

    article, log = run_captured(load_source, source_path)
    log_parts.append(log)
    if article is None:
        return ("### ✗ The source could not be used\nSee the run log below.",
                "\n".join(log_parts), None, gr.update(interactive=False), gr.update(interactive=False))

    return (format_article(article), "\n\n".join(p for p in log_parts if p), article,
            gr.update(interactive=True), gr.update(interactive=False))


def generate_script(article: dict | None):
    """Step 2: context → prompt → LLM (with format check and one retry) → save."""
    if not article:
        return "", "### Get a news article first.", "", None, gr.update(interactive=False)

    context, log1 = run_captured(build_context, article, output_path=UI_CONTEXT)
    if context is None:
        return "", "### ✗ Could not build the context", log1, None, gr.update(interactive=False)

    messages = build_prompt(context)
    script, log2 = run_captured(generate_valid_script, messages)
    log = "\n".join(filter(None, [log1, log2]))
    if script is None:
        return format_prompt(messages), "### ✗ No valid script was produced\nSee the run log below.", log, None, gr.update(interactive=False)

    _, log3 = run_captured(save_script, script, article, MODEL, path=UI_SCRIPT)
    header = (f"**{count_words(script)} spoken words** · {len(script_lines(script))} turns · model `{MODEL}` · "
              f"passed the format check\n\n---\n\n")
    return (format_prompt(messages), header + format_script(script), "\n".join(filter(None, [log, log3])),
            script, gr.update(interactive=True))


def generate_podcast(script: str | None):
    """Step 3: two-voice MP3 from the saved script, played in the page."""
    if not script or not UI_SCRIPT.exists():
        return None, "Generate a script first."
    # A new file name per run, so the browser never plays a cached older episode.
    audio_path = UI_DIR / f"podcast_{datetime.now():%Y%m%d_%H%M%S}.mp3"
    result, log = run_captured(make_podcast_audio, script_path=UI_SCRIPT, audio_path=audio_path)
    if result is None:
        return None, log or "✗ Audio could not be created."
    return str(result), log


# ----- Layout -------------------------------------------------------------------------------

def build_ui() -> gr.Blocks:
    with gr.Blocks(title="AI News Podcast Creator") as demo:
        article_state = gr.State(None)
        script_state = gr.State(None)

        gr.Markdown(
            "# 🎧 AI News Podcast Creator\n"
            "One AI news article → a **source-grounded** two-host podcast for **bootcamp students learning AI**.  \n"
            f"Script: `{MODEL}` · audio: `{TTS_MODEL}` "
            f"(Host A = {VOICES['HOST_A']}, Host B = {VOICES['HOST_B']}) · context method: **direct injection**"
        )

        # Step 1
        gr.Markdown("## 1 · Source article")
        with gr.Row():
            mode = gr.Radio([LATEST, SAVED], value=LATEST, label="Article", scale=3)
            get_btn = gr.Button("📰 Get news article", variant="primary", scale=1)
        article_md = gr.Markdown("*No article loaded yet.*", latex_delimiters=[],
                                 elem_classes="scroll-box")
        with gr.Accordion("Run log: fetch, inspect and clean", open=False):
            article_log = gr.Textbox(lines=10, show_label=False)

        # Step 2
        gr.Markdown("## 2 · Podcast script")
        script_btn = gr.Button("✍️ Generate script", variant="primary", interactive=False)
        with gr.Accordion("Prompt sent to the LLM (system + user message with the source context)", open=False):
            prompt_box = gr.Code(language="markdown", show_label=False, lines=20)
        script_md = gr.Markdown("*No script yet.*", latex_delimiters=[], elem_classes="scroll-box")
        with gr.Accordion("Run log: context, LLM call, format check", open=False):
            script_log = gr.Textbox(lines=8, show_label=False)

        # Step 3
        gr.Markdown("## 3 · Podcast audio")
        audio_btn = gr.Button("🎙️ Generate podcast", variant="primary", interactive=False)
        audio_player = gr.Audio(label="Two-voice episode (AI-generated voices)", type="filepath")
        audio_log = gr.Textbox(label="Run log: text-to-speech", lines=4)

        get_btn.click(get_article, inputs=mode,
                      outputs=[article_md, article_log, article_state, script_btn, audio_btn])
        script_btn.click(generate_script, inputs=article_state,
                         outputs=[prompt_box, script_md, script_log, script_state, audio_btn])
        audio_btn.click(generate_podcast, inputs=script_state, outputs=[audio_player, audio_log])
    return demo


CSS = ".scroll-box { max-height: 520px; overflow-y: auto; padding: 0 12px; }"

if __name__ == "__main__":
    UI_DIR.mkdir(parents=True, exist_ok=True)
    build_ui().launch(theme=gr.themes.Soft(), css=CSS, allowed_paths=[str(UI_DIR)], inbrowser=True)
