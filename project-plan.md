# From Article to Podcast: A Two-Host Script

## Summary

Build a Python application that finds a public artificial intelligence news article with NewsAPI, extracts the full text from the publisher's website, turns that single source into a Brazilian Portuguese podcast script, and generates the spoken audio. The episode will be an approximately three-minute conversation between two hosts for busy people interested in technology.

The MVP delivers a Markdown script and an MP3 with alternating voices. GPT-4o generates the script; a separate text-to-speech call generates the audio for each line.

## Project Decisions

| Decision | Choice |
| --- | --- |
| Source | One public artificial intelligence news article discovered through NewsAPI and extracted from the original publisher's page |
| Task | Adapt the article into an approximately three-minute podcast script using only facts from the source |
| Audience | Busy people who want to understand technology news during their commute |
| Artifacts | A conversational script and an audio episode |
| Formats | `output/podcast-script.md` and `output/podcast.mp3`; script lines begin with `HOST_A:` or `HOST_B:` |
| Artifact language | Brazilian Portuguese; the source article may be in English |
| Provider and models | OpenAI API: `gpt-4o` through the Responses API to create the script, and `gpt-4o-mini-tts` to synthesize the spoken lines |
| Context method | Direct injection of the full text of one article |
| Known limitation | Extraction can fail on paywalled or JavaScript-heavy pages, and the script relies on one source without independent fact-checking |
| Next improvement | Add duration controls and edit pauses or transitions in the audio |

## Workflow and Scope

1. Search for English-language candidates with the [NewsAPI Everything endpoint](https://newsapi.org/docs/endpoints/everything), using terms such as `"artificial intelligence" OR "generative AI"`.
2. Choose an accessible article from an allowed publisher. NewsAPI provides metadata and snippets; the application must retrieve the full text from the article URL with `trafilatura`.
3. Save the title, publisher, URL, publication date, and extracted text locally in `data/source_article.json`. Later runs load this file to reproduce the result; `--refresh` searches for another article.
4. Clean and inspect the text. Treat empty content or text under 500 characters as unusable; never generate the script from NewsAPI's truncated snippet.
5. Accept an editable content task, build a prompt that defines the role, audience, duration, format, and source-grounding rules, then send the text to OpenAI.
6. Display the title, publisher, URL, context length, and a preview of the text used. Save the validated script to `output/podcast-script.md`.
7. Send each spoken line to the speech API using one consistent voice per host, combine the clips in script order, and save `output/podcast.mp3`.

**Context method, in three sentences:** The application sends the full text of the selected article directly to the model. One short article fits in the model's context and lets each line be grounded in the same source. Semantic search or RAG would add steps without helping this first version, which uses only one article.

## Environment and Project Structure

- Develop in Python and Jupyter Notebook with Miniconda and Visual Studio Code.
- Keep `app.py` as the runnable entry point and use `podcast_creator.ipynb` to inspect the source, prompt, and result.
- Use `requests`, `trafilatura`, `openai`, `python-dotenv`, `jupyter`, `ipykernel`, and `pydub`; install `ffmpeg` in the environment to combine audio clips.
- Read `NEWS_API_KEY`, `OPENAI_API_KEY`, `OPENAI_MODEL=gpt-4o`, and `OPENAI_TTS_MODEL=gpt-4o-mini-tts` from `.env`. Commit only `.env.example` with variable names and placeholder values, never real keys.
- Access to the specified OpenAI models is required and depends on the account. The [standard GPT-4o model](https://developers.openai.com/api/docs/models/gpt-4o) generates text, not audio. [GPT-4o mini TTS](https://developers.openai.com/api/docs/guides/text-to-speech) is used for speech and is scheduled to shut down on January 6, 2027; check the speech API before implementation.
- Generate each spoken line with a consistent voice for each host, then combine the clips into an MP3. Identify the audio as AI-generated narration.

## Definition of Done

- `app.py` loads a saved source or retrieves another with `--refresh`, accepts a task, and clearly shows the source and context used.
- The application sends the cleaned text to `gpt-4o`, produces a source-grounded script, and saves the Markdown file.
- The application generates and saves `output/podcast.mp3` with one voice per host; if the speech API fails, it preserves the script and clearly reports that the audio was not generated.
- The script has a title, a script section, alternating `HOST_A` and `HOST_B` lines, and an approximate duration of three minutes (about 350–450 words).
- The script adds no outside facts; when the article does not provide information, the script acknowledges that gap.
- The application gives clear messages for a missing source, unusable text, API failures, and invalid output format.
- The README documents the purpose, dependencies, environment variables, run instructions, one limitation, and one next improvement.
- The repository includes a generated script and excludes secrets and any full article text that cannot be reused.
- The student gives a 3–5 minute demonstration and submits the repository link.

## Time Budget

| Stage | Time |
| --- | ---: |
| Environment and API access | 35 min |
| Find and extract one article | 40 min |
| Clean and inspect the source; notebook | 15 min |
| Prompt and OpenAI integration for the script | 30 min |
| Generate and assemble the audio | 55 min |
| Validation, error handling, and README | 35 min |
| Final run and demonstration | 30 min |
| **Total** | **4 hours** |

The detailed execution plan is in [execution-plan.md](execution-plan.md). NewsAPI's Developer plan is for development, has a 24-hour delay, and searches articles up to one month old; its endpoint does not provide the full article text. Review [NewsAPI pricing and limits](https://newsapi.org/pricing) before starting. GPT-4o mini TTS has a scheduled shutdown, so MP3 generation requires completing the project before that date or adapting the speech step to an API supported at the time of implementation.
