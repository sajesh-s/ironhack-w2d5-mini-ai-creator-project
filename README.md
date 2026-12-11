# AI News Podcast Creator

A one-source, NotebookLM-style Python app. It takes one AI news article and turns it into a short two-host podcast discussion, as a script and (optionally) audio.

- **Lab brief and rubric:** [brief.md](brief.md)
- **Step-by-step plan:** [instructions.md](instructions.md)

## Team

- Edgar Gandolfi
- Kruthika
- Sajesh S

## Purpose and audience

Bootcamp students learning AI rarely have time to read the week's AI news in depth. This app picks one recent AI news article and turns it into a short conversation between two hosts. One host explains; the other asks the questions a learner would ask. Every fact in the script comes from the article, and the hosts say so when the article doesn't cover something.

## Project decisions

| Decision | Our answer |
| --- | --- |
| Source | One AI-related news article found with NewsAPI (`/everything`, query `"artificial intelligence" OR "generative AI"` in the title or description, limited to AI-focused sites that aren't paywalled), full text extracted from its URL with `trafilatura` and saved to `data/source_article.json`. The article used: TechCrunch, *World Mechanics launches with $30 million to peer inside the AI that powers robots* (2026-12-09) |
| Question or content task | Turn the article into a two-host podcast discussion: what happened, why it matters, and one key AI concept explained simply |
| Audience | Bootcamp students learning AI who want to understand this week's news |
| Content artifact | Podcast script, plus an optional MP3 |
| Output format | `output/podcast_script.md`, where every script line starts with `HOST_A:` or `HOST_B:`; `output/podcast.mp3` (two voices) |
| Script language | English, the same as the source, so each line can be checked against the article |
| LLM provider and model | OpenAI: `gpt-4o-mini` for the script, `tts-1` for the audio |
| Context method | Direct injection |
| Why this context method fits one source | One news article is about 3,000–8,000 characters, which fits easily in `gpt-4o-mini`'s context window, so the model can see the whole source at once. Retrieval (chunking, embeddings, search) would add cost, build time and failure points without any benefit for a single short article. One direct call is the cheapest and fastest path for a one-day MVP, and it makes the context easy to show: it's saved to `output/context_sent.txt`. |
| One known limitation | Full-text extraction fails on paywalled or JavaScript-heavy sites, and the script relies on one source with no independent fact-check |
| Next improvement | Add an automatic **fact check**: a second, cheap LLM pass (or exact matching for numbers, names and quotes) that checks each script line against `context_sent.txt` and flags anything the article doesn't support. Our test runs showed why it matters. They passed the format check but still sometimes merged two facts (e.g. "lower AI literacy" was attached to the wrong group of companies) or added a little general knowledge (a textbook definition of a hypersphere). |

## Source content and reuse

`data/source_article.json` holds the full text of one publicly available news article, with its title, publisher, URL and publication date. The text is committed only so the course instructor can reproduce the result exactly. It is used for non-commercial course work, and all rights stay with the original publisher; the original article is at the URL in the file. Running `python app.py --refresh` fetches a new article instead.

## Setup

**Prerequisites**
- Python **3.10 or newer** (tested with 3.12). The code uses `str | None` type hints.
- An **OpenAI API key** (script and audio). A **NewsAPI key** is only needed for `--refresh`, because the saved article in `data/` is used by default.
- **ffmpeg**, only for the optional MP3: `brew install ffmpeg` (macOS) or `sudo apt install ffmpeg` (Linux).

**Install**

```bash
git clone https://github.com/sajesh-s/ironhack-w2d5-mini-ai-creator-project.git
cd ironhack-w2d5-mini-ai-creator-project
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then open `.env` and fill in your keys.

**Required packages** (`requirements.txt`)

| Package | Used for |
| --- | --- |
| `requests` | NewsAPI search |
| `trafilatura` | Full-text extraction from the article URL |
| `python-dotenv` | Loading keys from `.env` |
| `openai` | `gpt-4o-mini` script and `tts-1` audio |
| `pydub` | Joining the audio clips into one MP3 (needs `ffmpeg`) |
| `gradio` | Optional demo UI (`ui.py`) |
| `audioop-lts` | Installed automatically on Python 3.13+, where `pydub`'s `audioop` module was removed |
| `pytest` | Tests (development only) |

**Environment variables** (in `.env`, never committed; `.env` is in `.gitignore`)

| Variable | Needed for |
| --- | --- |
| `OPENAI_API_KEY` | Script generation and audio (required) |
| `NEWS_API_KEY` | `python app.py --refresh` only |

**Check the setup**

```bash
which python
pytest
```

`which python` must point inside `.venv`. `pytest` should report 31 passed; the tests make no API calls.

> **Troubleshooting:** `ModuleNotFoundError` usually means the wrong Python is active (for example conda `base` or an old venv). Run `deactivate`, then `source .venv/bin/activate`, and check `which python` again.

**Cost:** one full run is a few cents. The script is one `gpt-4o-mini` call (two if the format retry is needed); the audio is about 2,500 characters of `tts-1`.

## Project structure

```
app.py               entry point: runs the whole pipeline
ui.py                optional browser demo (Gradio): article → script → podcast
source_loader.py     NewsAPI search, full-text extraction, cleaning, load/save
context_builder.py   builds and saves the exact context sent to the LLM
prompt_builder.py    system and user messages (role, audience, grounding, format)
llm_client.py        OpenAI call, format check, one automatic retry
output_writer.py     format and grounding validation, saves the script
audio.py             optional two-voice MP3
test_*.py            31 unit tests (no API calls)
data/                the saved source article
output/              generated script, context evidence, MP3
evidence/            error-case evidence (Step 11)
```

## Run

```bash
python app.py                 # full pipeline: saved article → script → MP3
python app.py --refresh       # fetch a new AI article from NewsAPI first
python app.py --no-audio      # script only, skip the MP3
python app.py --show-prompt   # also print the full prompt sent to the LLM
```

`app.py` prints one numbered stage per step: (1) source, (2) inspect and clean, (3) select the context, (4) build the prompt, (5) generate the script with one automatic format retry, (6) save the script, (7) optional audio.

### Demo UI (optional)

```bash
python ui.py
```

This opens http://127.0.0.1:7860 in your browser. The page runs the same pipeline as `app.py`, one button per stage:

| Button | What it shows |
| --- | --- |
| 📰 **Get news article** | Choose *Latest AI article from NewsAPI* or *Saved article*. Shows the cleaned article: title, publisher, date, a link to the original, size, and all paragraphs |
| ✍️ **Generate script** | Calls `gpt-4o-mini`. Shows the full prompt (system and user message with the source context) and the script as a conversation, with the "the article doesn't say" grounding moment highlighted |
| 🎙️ **Generate podcast** | Makes the two-voice MP3 and plays it in the page |

Each step has a run log with the same messages as `app.py`, including the `✗` error messages. Buttons only become active once the previous step has succeeded. Everything the UI creates goes to `output/ui/`, which git ignores, so the UI never overwrites the committed article, script or MP3.

### Pipeline flow (example run)

```
[1/7] Getting the source article        → saved TechCrunch article
[2/7] Inspecting and cleaning           → 8,039 → 8,066 chars, 28 paragraphs, title suffix removed
[3/7] Selecting the context             → 8,334 chars saved to output/context_sent.txt + preview
[4/7] Building the prompt               → system 2,051 chars · user 8,571 chars
[5/7] Generating with gpt-4o-mini       → ✓ passed the format check (407 words), first try
[6/7] Saving the script                 → output/podcast_script.md (+ script printed)
[7/7] Two-voice audio                   → output/podcast.mp3 (172 seconds)
```

| Stage | Module · function | What happens |
| --- | --- | --- |
| 1 | `source_loader.fetch_and_save` (only with `--refresh`) | Search NewsAPI, extract the full text with `trafilatura`, save `data/source_article.json` |
| 2 | `source_loader.load_source` | Load the saved article, remove boilerplate, strip the publisher suffix from the title, reject text under 1,500 characters |
| 3 | `context_builder.build_context` | Header plus the whole cleaned article (direct injection), saved as evidence |
| 4 | `prompt_builder.build_prompt` | System message (role, audience, grounding, format) plus user message (task and source between markers) |
| 5 | `llm_client.generate_valid_script` | `gpt-4o-mini` call, format and grounding check, one automatic retry if the check fails |
| 6 | `output_writer.save_script` | Write the validated script with a metadata header |
| 7 | `audio.make_podcast_audio` (skip with `--no-audio`) | One `tts-1` call per turn (`onyx` / `nova`), joined into one MP3 |

First-time setup: see [Setup](#setup).

## Output

| File | What it is |
| --- | --- |
| `output/podcast_script.md` | **The generated artifact.** A header (article title, publisher, URL, dates, model, word count) and the validated two-host script |
| `output/context_sent.txt` | The exact source context sent to the LLM (source evidence) |
| `output/podcast.mp3` | Optional two-voice audio of the script |
| `output/podcast_script_invalid.md` | Only created if a script fails the format check twice; the good script is never overwritten |

### Latest run (Steps 9–10)

- **Source:** TechCrunch, "World Mechanics launches with $30 million to peer inside the AI that powers robots" (8,066 characters after cleaning, 28 paragraphs)
- **Context sent:** 8,334 characters, the whole article (direct injection, no truncation)
- **Script:** 407 spoken words, 17 turns, passed the format check on the first try. It includes the grounding moment: HOST_B asks what the article doesn't cover, and HOST_A answers *"The article doesn't say…"*
- **Audio (Step 10):** `output/podcast.mp3`, 172 seconds, made with OpenAI `tts-1`. HOST_A is the `onyx` voice and HOST_B is the `nova` voice. One TTS call per turn, with turns joined by `pydub` and a 350 ms pause between them. The MP3's tags label it as AI-generated voices. The audio cost about $0.04. Audio is optional: if it fails (no `ffmpeg`, API error), the script is still saved and the run reports why.

## Error handling

Every case prints a clear `✗` message and stops with exit code 1. **A failed run never overwrites the saved article, script or audio.** The full terminal output for each case is in [evidence/error_cases.md](evidence/error_cases.md).

| Case | How it was triggered | Message |
| --- | --- | --- |
| Source file is missing | moved `data/source_article.json` away | `✗ Source file not found: data/source_article.json. Run: python app.py --refresh` |
| Source has no usable text | article text replaced with boilerplate | `✗ Source has no usable text (46 chars). Try --refresh.` |
| Source file is corrupt (extra) | truncated JSON | `✗ Source file is corrupt (…). Run: python app.py --refresh` |
| LLM call fails | `OPENAI_API_KEY=sk-invalid-test-key` | `✗ OpenAI authentication failed. Check that OPENAI_API_KEY is valid.` |
| API key missing (extra) | `OPENAI_API_KEY=` | `✗ OPENAI_API_KEY is missing. Add it to your environment or .env file.` |
| Output does not match the format | simulated bad model output ([simulate_format_failure.py](evidence/simulate_format_failure.py)) | `⚠ … asking the model to fix it once` with the exact errors; if it fails again: `✗ Output format invalid after one retry`, and the rejected script is saved to `output/podcast_script_invalid.md` |
| Audio fails (optional step) | no `ffmpeg` or a TTS error | `✗ ffmpeg is not installed…` / `⚠ Audio was not created, but the script was saved successfully.` |

**The format check** (`output_writer.validate_script`) requires that:
- every line starts with `HOST_A: ` or `HOST_B: `
- both hosts speak
- there are at least 8 lines
- a HOST_A line contains "the article doesn't say"

A word count outside 280–520 and speakers that don't alternate are warnings only.

Tests: run `pytest` (31 tests, no API calls).

## Limitations and next improvement

**Limitations**
- Full-text extraction fails on paywalled or JavaScript-heavy sites. The loader skips those candidates, which is why the search is limited to AI-focused sites that aren't paywalled.
- One source and no independent fact-check: the script can only be as accurate as the article. The format check proves the structure and the grounding phrase, not that every sentence is true to the source.
- The LLM output varies between runs (temperature 0.4), so each run gives a slightly different script. The committed script and MP3 are from the same run.

**Next improvement**
Add an automatic fact check: a second, cheap LLM pass (or exact matching for numbers, names and quotes) that checks each script line against `output/context_sent.txt` and flags anything the article doesn't support. Our test runs showed this is the remaining gap: scripts that passed the format check still occasionally merged two facts or added a little general knowledge.
