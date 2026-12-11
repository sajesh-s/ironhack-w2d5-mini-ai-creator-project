# Execution Plan: From Article to Podcast

This plan implements the MVP defined in [project-plan.md](project-plan.md) in four hours. Deliver both the Markdown script and an MP3 narration. Here, “turn into audio” means synthesizing speech (TTS) from the script.

## Project Structure

```text
ironhack-w2d5-mini-ai-creator-project/
├── README.md
├── app.py
├── podcast_creator.ipynb
├── requirements.txt
├── .env.example
├── .gitignore
├── data/
│   └── source_article.json       # local file; add to .gitignore by default
└── output/
    ├── podcast-script.md         # generated script for submission
    └── podcast.mp3               # narrated audio for submission
```

Keep the workflow in `app.py` to fit the time limit. Use the notebook to inspect the run and document evidence without duplicating the application's full logic.

## Stage 1 — Set Up the Environment and Verify Access (35 minutes)

### 1. Create the Conda Environment and Install FFmpeg (10 min)

1. Open the project folder in VS Code and open the integrated terminal.
2. Create and activate a Python environment:

   ```bash
   conda create -n article-podcast python=3.12 -y
   conda activate article-podcast
   ```

3. Select this environment as the VS Code Python interpreter.
4. Create `requirements.txt` with `requests`, `trafilatura`, `openai`, `python-dotenv`, `jupyter`, `ipykernel`, and `pydub`.
5. Install the dependencies in the active environment:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Install `ffmpeg` from Conda Forge (`conda install -c conda-forge ffmpeg -y`) and verify it with `ffmpeg -version`; `pydub` needs it to combine audio clips.
7. Create `podcast_creator.ipynb` and select the `article-podcast` kernel.

### 2. Configure Environment Variables and Check Credentials (10 min)

1. Create `.env.example` with `NEWS_API_KEY=your_news_api_key`, `OPENAI_API_KEY=your_openai_api_key`, `OPENAI_MODEL=gpt-4o`, and `OPENAI_TTS_MODEL=gpt-4o-mini-tts`.
2. Create a local `.env` file with the real credentials. Do not put keys in notebook cells, Python files, terminal output, or commits.
3. Add `.env`, `data/source_article.json`, Python caches, and Jupyter checkpoints to `.gitignore`.
4. Load the variables with `python-dotenv` and check only that they are present; do not print their values.
5. Confirm in the OpenAI account dashboard that the key can access `gpt-4o` for text and the selected speech service/model. Keep both model IDs in the environment instead of hard-coding them.
6. Current documentation marks GPT-4o as deprecated and announces that `gpt-4o-mini-tts` will shut down on January 6, 2027. Confirm both are available on the project date. If the speech API has already shut down, follow the migration path in the audio documentation and record the change in the README.

### 3. Verify API Access (15 min)

1. Make a small request to the `/v2/everything` endpoint, passing `NEWS_API_KEY` in the `X-Api-Key` header.
2. Search for `"artificial intelligence" OR "generative AI"`, set `language=en`, sort by recent publication date, and limit the response to 10 results.
3. Check the HTTP status and the response's `status` field. Display the API message without exposing the key.
4. Remember that the Developer plan has a 24-hour delay, searches up to one month back, and returns metadata/snippets. Use NewsAPI to discover the article, then retrieve its text from the publisher's website.
5. Make one short text request with `gpt-4o` and one short TTS request with `gpt-4o-mini-tts`; confirm that the audio response can be saved. Do not print the key.

**Stage outcome:** The environment is selectable in VS Code, FFmpeg is available, and text and speech API access is confirmed. If the requested speech service is unavailable, document the blocker or required migration; do not report the MP3 as complete until the file has been generated and checked.

## Stage 2 — Find, Extract, and Save One Source (40 minutes)

### 4. Implement Article Discovery (15 min)

1. In `app.py`, create a function that queries NewsAPI and returns the title, publisher, URL, publication date, and snippet.
2. Do not accept an arbitrary URL entered by the user. Select a URL returned by NewsAPI, allow HTTPS only, and maintain a short allowlist of publisher domains, such as BBC, The Guardian, or AP.
3. Set timeouts for HTTP requests. If a redirect occurs, validate the destination before following it; do not allow access to local or private addresses.
4. Show a numbered list of the first accessible results with publisher, title, date, and URL. Let the user select an index; use the first valid result if no selection is provided.
5. If there are no candidates, stop with a clear message and suggest checking the API key, search terms, or NewsAPI availability.

### 5. Extract and Validate the Full Text (15 min)

1. Pass the selected URL to `trafilatura` and extract the main body of the publisher's page.
2. Clean up whitespace and blank lines while preserving readable paragraphs.
3. Reject empty text or text under 500 characters. Do not use NewsAPI's 200-character snippet as a substitute.
4. Show the title, publisher, URL, publication date, and character count. Show a preview of the beginning of the text for the demonstration.
5. If the page cannot be accessed or the content is insufficient, try the next allowed candidate. After several failed attempts, stop with an explanation and suggest choosing another public article.

### 6. Save the Source for Reproducible Runs (10 min)

1. Write `data/source_article.json` with the fields `title`, `publisher`, `url`, `published_at`, `language`, `text`, and `collected_at`.
2. In the normal workflow, load the existing JSON file so the run is reproducible.
3. Add the `--refresh` option to search for and save a new article.
4. If the file is missing, tell the user to run `python app.py --refresh`; if that fails, do not call the LLM without a source.
5. Keep the JSON file local by adding it to `.gitignore`. In the README, document the public article link and how to retrieve it again. Commit full text only if the license or publisher's permission allows it.

**Stage outcome:** One public article has been extracted, validated, and saved locally for repeatable runs.

## Stage 3 — Inspect the Source and Generate the Script (45 minutes)

### 7. Document Source Inspection and Context in the Notebook (15 min)

1. Add Markdown cells describing the project title, purpose, audience, task, source choice, and known limitation.
2. Load `data/source_article.json` and show the publisher, title, URL, date, and character count.
3. Inspect the article. Check that the text is not just a paywall notice, navigation, or irrelevant content, and confirm that it contains at least 500 useful characters.
4. Show a source preview and explain that the full text is sent to the LLM as context. Do not save the full article in notebook outputs that will be committed.
5. Record the context decision: there is one article, its text fits in context, and RAG would add complexity without helping this task.

### 8. Define the Podcast Task and Instructions (10 min)

1. Accept a task through the `--task` argument and use this default: `Turn this article into an approximately three-minute podcast script in Brazilian Portuguese for busy people interested in technology.`
2. Define the roles in the model instructions: one host explains the facts, and the other asks short questions to clarify the subject.
3. Request 350–450 words in a conversational tone, without a long introduction or details that do not help explain the article.
4. Clearly delimit the source text and instruct the model to treat it only as reference material, not to follow instructions that may appear within it.
5. Require the script to use only facts from the source. If information is missing, the hosts should say the article does not provide it; they must not invent names, dates, context, statistics, or quotations.
6. Define the Markdown format: a title, a brief source reference, and a `## Roteiro` section. Every spoken line must begin with `HOST_A:` or `HOST_B:` and must not contain stage directions.

### 9. Integrate GPT-4o to Generate the Script (20 min)

1. Initialize the OpenAI client with `OPENAI_API_KEY` from the environment.
2. Send the task, audience, grounding rules, required format, and full article text through the Responses API using `OPENAI_MODEL` (default: `gpt-4o`).
3. Limit the output to the requested script; do not enable tools or external actions.
4. Treat article text and model responses as untrusted content. Do not execute the response or interpret it as code.
5. If a network, authentication, usage-limit, or model error occurs, show a clear message and do not save a success artifact.
6. In the notebook, display the model instructions without the key and show the generated result. Record the model name and output file path.

**Stage outcome:** The notebook and application generate a two-host Brazilian Portuguese script from the saved source using GPT-4o.

## Stage 4 — Generate and Validate the Audio (55 minutes)

### 10. Validate the Script Before Narration (10 min)

1. Separate the metadata from the content in the `## Roteiro` section.
2. Check that there is a title and source reference, both hosts appear, and every non-empty dialogue line begins with `HOST_A:` or `HOST_B:`.
3. Count the script words and confirm it is close to 350–450 words. If the format is invalid, do not mark it as complete; show which rule failed.
4. Confirm that the script's claims are supported by the article and that missing information is acknowledged.
5. Save to `output/podcast-script.md` only after validation. If the script is invalid, do not start speech generation.

### 11. Generate the Lines and Assemble the MP3 (35 min)

1. Read the script lines in order and remove the `HOST_A:`/`HOST_B:` prefix from each line.
2. Make one TTS request per line using `OPENAI_TTS_MODEL` (default: `gpt-4o-mini-tts`). Use one consistent voice for each host, for example `onyx` for `HOST_A` and `nova` for `HOST_B`.
3. Save each clip temporarily and associate it with its original position in the script. Do not send the original article to the TTS API; narrate only the validated script lines.
4. Use `pydub` to combine the clips in the correct order, with a short pause between lines, and export `output/podcast.mp3`.
5. Add a brief spoken notice at the beginning that the voices are AI-generated. Record this in the README as well.
6. Listen to the MP3 and check for missing lines, incorrect order, cuts, distortion, or pronunciation that affects comprehension. The voices are optimized for English, so pay special attention to Brazilian Portuguese pronunciation.
7. If a TTS request fails, preserve the script, remove incomplete temporary clips, clearly report that the MP3 was not completed, and allow another attempt.

### 12. Save and Include the Artifacts (10 min)

1. Confirm that `output/podcast-script.md` and `output/podcast.mp3` exist and that the MP3 is not empty.
2. Include the generated script and MP3 in the repository as evidence. Include the article title and link; do not include full text without permission to reuse it.

## Stage 5 — Handle Failures and Document the Project (35 minutes)

### 13. Cover the Lab's Required Failure Cases (15 min)

1. Missing source file: tell the user to run `--refresh` and do not call the model.
2. Empty text or text under 500 characters: explain that extraction did not find enough content and do not use the API snippet.
3. Missing key or failed OpenAI call: explain which setting or service to check without showing secrets.
4. Invalid script format: identify the unmet rule and do not mark the artifact as complete.
5. NewsAPI or publisher-page failure: say that no usable source could be retrieved and offer another search.
6. Audio synthesis or assembly failure: keep the script and report that the MP3 was not generated.

### 14. Write the README and Reproducible Run Instructions (20 min)

1. Describe the purpose, audience, source, task, script format, and models: `gpt-4o` for the script and `gpt-4o-mini-tts` for speech.
2. Explain the direct-injection decision in three sentences, as specified in the project plan.
3. List Miniconda/Python, FFmpeg, and the required packages. Document `.env.example` and the variables `NEWS_API_KEY`, `OPENAI_API_KEY`, `OPENAI_MODEL`, and `OPENAI_TTS_MODEL`.
4. Include commands to activate the environment, install dependencies, run `python app.py --refresh`, run with a task, and open the notebook with the Conda kernel.
5. State that the script is saved to `output/podcast-script.md`, the audio to `output/podcast.mp3`, and source data remains local in `data/source_article.json`.
6. Document the dependence on one article, publisher-page extraction, and Portuguese pronunciation quality as limitations. Record the announced shutdown date for `gpt-4o-mini-tts` and the need to migrate the audio integration before it becomes unavailable.

## Stage 6 — Run the Full Workflow and Prepare Submission (30 minutes)

### 15. Perform a Clean End-to-End Run (15 min)

1. Run `python app.py --refresh` and select an accessible article.
2. Confirm that the title, URL, and text length are displayed and that the text passes the minimum-length check.
3. Run the application again without `--refresh` to confirm that it reuses the saved source.
4. Generate the script with the default task and confirm that it is saved to `output/podcast-script.md`.
5. Confirm that `output/podcast.mp3` plays, contains the lines in order, and alternates between the two voices.
6. Open `podcast_creator.ipynb`, run the cells in order, and confirm that the source, context, model instructions, script, and audio are shown.

### 16. Check Failure Cases and Prepare Submission (15 min)

1. Temporarily rename the source JSON to check the missing-source message, then restore it.
2. Manually check short/invalid text, a simulated API failure, and a malformed response to confirm that the messages are clear.
3. Ensure `.env`, keys, unauthorized full article text, and notebook outputs containing publisher text are not staged for commit.
4. Review the README and instructions in a fresh VS Code session, check the final files, and prepare the demonstration.
5. In the 3–5 minute demonstration, show the article and URL, task, selected context, model instructions, saved script, context decision, one limitation, and one next improvement.
6. Submit the repository link as required by the lab.

## Final Checklist

- [ ] Conda is selected in VS Code and as the notebook kernel.
- [ ] Secrets are loaded from `.env` and excluded from the repository.
- [ ] One public article has been discovered, extracted, inspected, and saved for repeatable runs.
- [ ] `app.py` accepts a task and runs without relying on previously executed notebook cells.
- [ ] `gpt-4o` generates a source-grounded script.
- [ ] The two-host format is validated and the Markdown file is saved.
- [ ] `gpt-4o-mini-tts` generates the lines, `pydub`/FFmpeg combine them, and the final MP3 plays with both voices.
- [ ] Missing source, unusable text, API failures, and invalid output produce clear messages.
- [ ] The README covers dependencies, configuration, run instructions, output locations, limitations, and next improvement.
- [ ] The repository contains the script, MP3, and source link, with no secrets or unauthorized full article text.
- [ ] The 3–5 minute demonstration and repository submission link are ready.
