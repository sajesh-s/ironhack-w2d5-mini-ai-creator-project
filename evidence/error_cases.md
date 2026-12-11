# Step 11: Error cases (evidence)

Each case was triggered on purpose on 2026-12-11. Terminal output is trimmed to the stage lines and messages.
After every case, `data/source_article.json`, `output/podcast_script.md` and `output/podcast.mp3` were checked with checksums and were **unchanged**: a failed run never overwrites a good result.

## 1. The source file is missing

How: move `data/source_article.json` away, then run `python app.py --no-audio`.

```
[1/6] Getting the source article
[2/6] Inspecting and cleaning the source
✗ Source file not found: data/source_article.json. Run: python app.py --refresh
(exit code: 1)
```

## 2. The source contains no usable text

How: replace the article text with boilerplate and one short sentence, then run `python app.py --no-audio`.

```
[1/6] Getting the source article
[2/6] Inspecting and cleaning the source
✗ Source has no usable text (46 chars). Try --refresh.
(exit code: 1)
```

**Extra: the source file is corrupt** (truncated JSON):

```
✗ Source file is corrupt (data/source_article.json: Invalid control character at: line 1 column 18 (char 17)). Run: python app.py --refresh
(exit code: 1)
```

## 3. The LLM call fails

How: `OPENAI_API_KEY=sk-invalid-test-key python app.py --no-audio`

```
[3/6] Selecting the context for the LLM (direct injection)
✓ Saved source context to: output/context_sent.txt
[4/6] Building the prompt
[5/6] Generating the podcast script with gpt-4o-mini
✗ OpenAI authentication failed. Check that OPENAI_API_KEY is valid.
✗ No valid script was produced. The previously saved script (if any) is unchanged.
(exit code: 1)
```

**Extra: the API key is missing** (`OPENAI_API_KEY= python app.py --no-audio`):

```
✗ OPENAI_API_KEY is missing. Add it to your environment or .env file.
✗ No valid script was produced. The previously saved script (if any) is unchanged.
(exit code: 1)
```

Rate-limit, timeout and connection errors each have their own message in `llm_client.py` (not triggered here).

## 4. The output does not match the requested format

How: `evidence/simulate_format_failure.py` replaces the OpenAI call with a fake one that returns badly formatted text (`**HOST_A:**`, `Host B:`, a `Narrator:` line, no grounding phrase). No API calls are made.

**4a: the automatic retry fixes it** (the first reply is bad, the retry is valid):

```
[5/6] Generating the podcast script with gpt-4o-mini
⚠ Output does not match the requested format; asking the model to fix it once:
   - Line 1 has no HOST_A:/HOST_B: prefix: '**HOST_A:** Welcome to the show!'
   - Line 2 has no HOST_A:/HOST_B: prefix: 'Host B: Thanks.'
   - Line 3 has no HOST_A:/HOST_B: prefix: 'Narrator: (music plays)'
   - Both hosts must speak; found only: ['HOST_A'].
   - Only 4 lines; expected at least 8.
   - Missing the grounding moment: no HOST_A line contains "the article doesn't say".
✓ Script passed the format check (98 spoken words).
[6/6] Saving the script
(exit code: 0)
```

**4b: it fails twice, so the script is rejected:**

```
⚠ Output does not match the requested format; asking the model to fix it once:
   - (same six errors)
✗ Output format invalid after one retry:
   - (same six errors)
✗ Rejected script kept for review at: output/podcast_script_invalid.md
✗ No valid script was produced. The previously saved script (if any) is unchanged.
(exit code: 1)
```

The rejected file from this run is kept as [format_failure_example.md](format_failure_example.md).

## Audio step (optional)

Covered by `test_audio.py`: a missing script or a missing `ffmpeg` stops **before** any paid TTS call, with a clear message. If text-to-speech fails during `app.py`, the run prints `⚠ Audio was not created, but the script was saved successfully.`

## Automated tests

`pytest`: 31 tests pass (loader, writer and format check, audio parsing and pre-checks), with no API calls.
