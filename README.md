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
| Source | One AI-related news article found with NewsAPI (`/everything`, `q="artificial intelligence"`), full text extracted from its URL with `trafilatura` and saved to `data/source_article.json` |
| Question or content task | Turn the article into a two-host podcast discussion: what happened, why it matters, and one key AI concept explained simply |
| Audience | Bootcamp students learning AI who want to understand this week's news |
| Content artifact | Podcast script, plus an optional MP3 |
| Output format | `output/podcast_script.md`, where every script line starts with `HOST_A:` or `HOST_B:`; `output/podcast.mp3` (two voices) |
| Script language | English, the same as the source, so each line can be checked against the article |
| LLM provider and model | OpenAI: `gpt-4o-mini` for the script, `tts-1` for the audio |
| Context method | Direct injection |
| Why this context method fits one source | One news article is about 3,000–8,000 characters, which fits easily in `gpt-4o-mini`'s context window, so the model can see the whole source at once. Retrieval (chunking, embeddings, search) would add cost, build time and failure points without any benefit for a single short article. One direct call is the cheapest and fastest path for a one-day MVP, and it makes the context easy to show: it's saved to `output/context_sent.txt`. |
| One known limitation | Full-text extraction fails on paywalled or JavaScript-heavy sites, and the script relies on one source with no independent fact-check |
| Next improvement | _to be filled in after the first full run_ |

## Source content and reuse

`data/source_article.json` holds the full text of one publicly available news article, with its title, publisher, URL and publication date. The text is committed only so the course instructor can reproduce the result exactly. It is used for non-commercial course work, and all rights stay with the original publisher; the original article is at the URL in the file. Running `python app.py --refresh` fetches a new article instead.

## Setup

_To be completed in Step 12._

## Run

```bash
python app.py                 # full pipeline: saved article → script → MP3
python app.py --refresh       # fetch a new AI article from NewsAPI first
python app.py --no-audio      # script only, skip the MP3
python app.py --show-prompt   # also print the full prompt sent to the LLM
```

`app.py` prints one numbered stage per step: (1) source, (2) inspect and clean, (3) select the context, (4) build the prompt, (5) generate the script with one automatic format retry, (6) save the script, (7) optional audio.

### Pipeline flow (example run)

```
[1/7] Getting the source article        → saved TechCrunch article
[2/7] Inspecting and cleaning           → 8,039 → 8,066 chars, 28 paragraphs, title suffix removed
[3/7] Selecting the context             → 8,334 chars saved to output/context_sent.txt + preview
[4/7] Building the prompt               → system 2,051 chars · user 8,571 chars
[5/7] Generating with gpt-4o-mini       → ✓ passed the format check (374 words), first try
[6/7] Saving the script                 → output/podcast_script.md (+ script printed)
[7/7] Two-voice audio                   → output/podcast.mp3 (156 seconds)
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

_Setup steps are completed in Step 12._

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
- **Script:** 374 spoken words, 17 turns, passed the format check on the first try. It includes the grounding moment: HOST_B asks what the article doesn't cover, and HOST_A answers *"The article doesn't say…"*
- **Audio (Step 10):** `output/podcast.mp3`, 156 seconds, made with OpenAI `tts-1`. HOST_A is the `onyx` voice and HOST_B is the `nova` voice. One TTS call per turn, with turns joined by `pydub` and a 350 ms pause between them. The MP3's tags label it as AI-generated voices. The audio cost about $0.04. Audio is optional: if it fails (no `ffmpeg`, API error), the script is still saved and the run reports why.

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
