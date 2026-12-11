# Instructions: AI News Podcast Creator

Step-by-step plan for the Mini AI Creator Project. The full brief and the rubric are in [README.md](README.md).

## What we are building

A Python app that:

1. Finds one AI-related news article with NewsAPI.
2. Extracts the article's full text and saves it to `data/`.
3. Cleans the text and checks that enough of it is usable.
4. Sends the article to OpenAI (`gpt-4o-mini`) with a prompt to write a two-host podcast discussion.
5. Checks that the script has the right format (`HOST_A:` / `HOST_B:` lines).
6. Saves the script, and the context that was sent, to `output/`.
7. (Optional) Turns the script into a two-voice MP3 with OpenAI `tts-1`.

**Audience:** bootcamp students learning AI who want to understand this week's news.

## Target repository structure

```
ironhack-w2d5-mini-ai-creator-project/
├── README.md              # our documentation (decisions table, setup, run)
├── instructions.md        # this file
├── app.py                 # entry point: runs the whole pipeline
├── source_loader.py       # NewsAPI search + full-text extraction + save/load
├── prompt_builder.py      # builds the podcast prompt
├── llm_client.py          # OpenAI chat call
├── output_writer.py       # format check + save files
├── audio.py               # optional: script -> two-voice MP3
├── data/
│   └── source_article.json
├── output/
│   ├── podcast_script.md
│   ├── context_sent.txt
│   └── podcast.mp3        # optional
├── requirements.txt
├── .env.example
└── .gitignore
```

Rubric rows, used below to show what each step earns:
**R1** pipeline · **R2** LLM integration · **R3** context decision · **R4** quality and error handling · **R5** documentation and demo.

---

## Step 0: Scaffold and environment (20 min) · R4, R5

**Goal:** a safe project skeleton before any code or keys exist.

- Create `.gitignore` with `.env`, `.venv/`, `__pycache__/` and `*.pyc`.
- Create `.env.example` with the key names and no values: `OPENAI_API_KEY=` and `NEWS_API_KEY=`.
- Create `requirements.txt`: `requests`, `python-dotenv`, `trafilatura`, `openai`, `pydub`.
- Create a virtual environment and install the requirements.
- Create your real `.env` (copy the keys from the Day 4 lab).
- For audio: run `brew install ffmpeg`, then check it with `which ffmpeg`.

**Pitfalls:** create `.gitignore` *before* `.env`. Use the venv's python (`which python` should point inside `.venv`).

**Done when:** `git status` does not list `.env`, and `python -c "import trafilatura, openai, pydub"` runs without errors.

---

## Step 1: Decisions table (15 min) · R3, R5

**Goal:** record the project decisions in `README.md`.

Rewrite `README.md` as our own documentation (the original brief can stay at the bottom or move to `brief.md`). Fill in the table:

| Decision | Our answer |
|---|---|
| Source | One AI-related news article found with NewsAPI (`/everything`, `q="artificial intelligence"`), full text extracted from its URL and saved to `data/source_article.json` |
| Question or content task | Turn the article into a two-host podcast discussion |
| Audience | Bootcamp students learning AI who want to understand this week's news |
| Content artifact | Podcast script, plus an optional MP3 |
| Output format | Markdown with every line starting `HOST_A:` or `HOST_B:`; an MP3 in `output/` |
| LLM provider and model | OpenAI `gpt-4o-mini` (script) and `tts-1` (audio) |
| Context method | Direct injection |
| Why this context method fits one source | (three sentences: source size, cost, time) |
| One known limitation | Full-text extraction fails on paywalled or JavaScript-heavy sites; it relies on one source with no fact cross-check |

**Done when:** every row has an answer in our own words.

---

## Step 2: Search for an article (20 min) · R1

**File:** `source_loader.py`

**Goal:** get a list of candidate AI articles from NewsAPI.

- Use the `/everything` endpoint (not `/top-headlines`, which has no AI filter).
- Parameters: `q` (AI keywords), `language="en"`, `sortBy="publishedAt"`, `pageSize` (5–10).
- Send the key in the `X-Api-Key` header, as in Day 4, so it never appears in a URL or an error message.
- Use `timeout=` and `raise_for_status()`, and check `data["status"] == "ok"`.

**Pitfalls:** the free plan's `content` field is cut off at about 200 characters (`"… [+3412 chars]"`). It is **not** the article. Use it only to pick a candidate.

**Done when:** running the file prints 5–10 titles with their source names and URLs.

---

## Step 3: Extract the full text and save it (25 min) · R1, R4

**File:** `source_loader.py`

**Goal:** turn one candidate URL into full article text, saved to disk.

- For each candidate, download the page with `trafilatura` and extract its text.
- Keep the **first** article whose extracted text is long enough (e.g. at least 1,500 characters). Skip paywalled or empty pages.
- Save `data/source_article.json` with `title`, `source`, `url`, `published_at`, `fetched_at` and `text`.
- Write a `load_source()` function that reads that file. This is how the app normally gets its source, which keeps runs reproducible.
- A `--refresh` option in `app.py` (Step 9) fetches a new article. Without it, the app uses the saved file.

**Pitfalls:** some sites block scrapers, so loop over the candidates instead of failing on the first one. Don't save a stub.

**Done when:** `data/source_article.json` exists and the printed character count is in the thousands, not about 200.

---

## Step 4: Inspect and clean the source (20 min) · R1, R4

**Goal:** know what you are sending, and remove the noise.

- Print an inspection summary: title, source, URL, characters, words and paragraphs.
- Clean the text:
  - collapse repeated blank lines and spaces
  - remove boilerplate lines (e.g. "Subscribe", "Advertisement", "Sign up", cookie notices)
  - remove very short leftover lines
- After cleaning, run the **usable-text check**: if the text is under your threshold, stop with a clear message such as `✗ Source has no usable text (312 chars). Try --refresh.`

**Error cases covered:** *source file is missing* (no JSON and no `--refresh`) → a clear message; *source contains no usable text* → a clear message.

**Done when:** the inspection summary prints before and after cleaning, and both error messages can be shown on purpose (rename the JSON; use a tiny test file).

---

## Step 5: Context selection (10 min) · R3

**Goal:** decide exactly what goes to the LLM, and prove it.

- Direct injection: the cleaned article plus its title, source, date and URL.
- Add a safety cap (e.g. 12,000 characters). If the article is longer, cut it off at a paragraph boundary and print a warning.
- Save the exact context to `output/context_sent.txt`. This is the "source evidence" the brief asks for.

**Done when:** `output/context_sent.txt` exists and the app prints its length.

---

## Step 6: The prompt (25 min) · R2

**File:** `prompt_builder.py`

**Goal:** a prompt that produces a useful, grounded script for *our* audience.

It must state:

- **Role:** two podcast hosts. HOST_A explains clearly; HOST_B is a curious learner who asks the questions a bootcamp student would ask.
- **Task:** discuss this one article: what happened, why it matters, one key AI concept explained simply.
- **Audience:** bootcamp students learning AI. Define jargon the first time it appears.
- **Length:** target words (about 400 words ≈ 3 minutes of audio).
- **Grounding rule:** use only facts from the article. If something isn't in the article, a host says so ("the article doesn't say").
- **Output format:** every line starts with `HOST_A:` or `HOST_B:`, with no stage directions, headings or markdown. End with a one-line takeaway.
- **Source block:** the context from Step 5, clearly marked with delimiters.

Use a system message (role and rules) plus a user message (task and source).

**Done when:** the full prompt prints and you can point to each of the elements above.

---

## Step 7: The LLM call (25 min) · R2, R4

**File:** `llm_client.py`

**Goal:** one function that sends the prompt and returns the script text.

- Load the key with `python-dotenv`. If `OPENAI_API_KEY` is missing, stop with a clear message.
- Call the chat completions API with `gpt-4o-mini` and a moderate `temperature`.
- Wrap it in `try/except` for the OpenAI errors (authentication, rate limit, connection, timeout). Print a clear message for each and return nothing.
- Optional: retry once on rate-limit or timeout errors.

**Error case covered:** *the LLM call fails* → a clear message. Test it with a fake key.

**Done when:** a real script comes back, and a wrong key gives a readable error instead of a traceback.

---

## Step 8: Format check and saving (20 min) · R4

**File:** `output_writer.py`

**Goal:** never save a broken script without saying so.

The format check should verify that:
- every non-empty line starts with `HOST_A:` or `HOST_B:` (a regex works well)
- both hosts appear
- there are at least N lines (e.g. 8)

If the check fails, print exactly what is wrong. Then either ask the LLM once more with a "fix the format" message, or save the script with a warning.

Save `output/podcast_script.md` with a short header (article title, source URL, date, model) and then the script.

**Error case covered:** *the output doesn't match the requested format* → a clear message.

**Done when:** a good script saves, and a fake bad script (test it by hand) is rejected with a clear reason.

---

## Step 9: Wire everything together in `app.py` (20 min) · R1

**Goal:** one command runs the whole path.

- Print an app title and a one-line purpose at the start.
- Order: load (or `--refresh` fetch) → inspect → clean → select context → build prompt → call the LLM → check the format → save → (optional) audio.
- Print a clear stage line for each step (`[1/6] Loading source…`).
- Options with `argparse`: `--refresh`, `--no-audio`.
- Show the selected context (or a preview of it) and the final script in the terminal.

**Done when:** `python app.py` works from start to finish and creates the files in `output/`. **Commit here.**

---

## Step 10: Optional audio (40 min) · R1 "exceeds"

**File:** `audio.py`

**Goal:** a two-voice MP3 of the script.

- Parse the script into `(speaker, text)` pairs.
- Map each host to a voice (e.g. `HOST_A` → `onyx`, `HOST_B` → `nova`).
- Make one `tts-1` call per line, load each result with `pydub`, add a short pause between lines, then join them all.
- Export to `output/podcast.mp3`.
- If TTS fails or `ffmpeg` is missing, print a clear message. The script is already saved, so the run still counts as a success.

**Pitfalls:** each TTS call has a 4,096-character limit (one line is fine). Watch the cost: a 400-word script is cheap; don't loop on retries. Wrap the TTS call in `try/except`.

**Done when:** `output/podcast.mp3` plays, with two distinct voices.

---

## Step 11: Test the error cases (15 min) · R4

Run each case on purpose and keep the terminal output (screenshots or a log in `output/` or `evidence/`):

| Case | How to trigger it | Expected message |
|---|---|---|
| Source file missing | rename `data/source_article.json` | `✗ Source file not found … run with --refresh` |
| No usable text | point it at a tiny or empty test article | `✗ Source has no usable text …` |
| LLM call fails | set a fake `OPENAI_API_KEY` | `✗ OpenAI call failed: authentication …` |
| Wrong format | feed a hand-written bad script to the checker | `✗ Output format invalid: line 3 has no HOST_ prefix` |

**Done when:** all four cases print clear messages, with no tracebacks.

---

## Step 12: README documentation (20 min) · R5

The README must include:

- Purpose and audience
- Source description (NewsAPI + full-text extraction; the article that was used)
- Setup: venv, `pip install -r requirements.txt`, `brew install ffmpeg`, copying `.env.example` to `.env`
- Required environment variables (names only)
- Run instructions: `python app.py`, `python app.py --refresh`, `python app.py --no-audio`
- Output file locations
- The decisions table (Step 1)
- Error handling (the table from Step 11)
- One limitation and one next improvement

**Done when:** a classmate could run it by reading only the README.

---

## Step 13: Clean-environment run (15 min) · R5

- Clone the repo into a temporary folder, or delete and recreate `.venv`.
- Follow the README step by step, exactly as written.
- Fix anything that was missing (a package, a step, a file path).
- Check that the generated `output/podcast_script.md` (and the MP3, if you made one) is committed.
- Run `git log -p | grep -i "sk-"` and check that no keys were ever committed.

**Done when:** a fresh run works, and the repo contains the source, the script, the context evidence and no secrets.

---

## Step 14: Demo preparation (20 min) · R5

3–5 minutes, in this order:

1. Source, task, audience and output, in one sentence each.
2. Run `python app.py` (or show a recorded clean run).
3. Show the task and the article that was chosen.
4. Show `output/context_sent.txt` (the selected context).
5. Show the prompt template in `prompt_builder.py`.
6. Show `output/podcast_script.md` and play 20 seconds of the MP3.
7. Explain why we used direct injection (size, cost, time).
8. One limitation, one next improvement.

**Done when:** you've rehearsed it once with a timer.

---

## Order and time

| Block | Steps | Time |
|---|---|---|
| Morning 1 | 0, 1, 2 | ~55 min |
| Morning 2 | 3, 4, 5 | ~55 min |
| Midday | 6, 7, 8 | ~70 min |
| Afternoon 1 | 9, then **commit**, then 11 | ~35 min |
| Afternoon 2 | 10 (optional audio) | ~40 min |
| Wrap-up | 12, 13, 14 | ~55 min |

**Rule:** get a working article → script path committed before you start the audio.

## Definition of done

- [ ] Source chosen and described (Steps 1–3)
- [ ] Task, audience and artifact defined (Step 1)
- [ ] App loads and processes the source (Steps 3–4)
- [ ] App sends the selected context to the LLM (Steps 5–7)
- [ ] App produces the podcast script (Step 7)
- [ ] App saves the result (Step 8)
- [ ] Context method explained (Step 1)
- [ ] At least one failure case handled (we handle four: Step 11)
- [ ] Setup and run instructions complete (Step 12)
- [ ] No secrets in the repo (Step 13)
- [ ] Repository link submitted
