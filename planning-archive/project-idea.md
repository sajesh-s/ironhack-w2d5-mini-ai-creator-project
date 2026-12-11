Three problems to plan for
1. NewsAPI doesn't give you the article itself. On the free plan, content is cut off at about 200 characters and ends with "… [+3412 chars]". If you feed that to the LLM, it will invent a podcast from one sentence, which fails "source-grounded". You have three ways around it:

Recommended: use NewsAPI only to pick the article (title, URL, source). Then fetch the full text from url with trafilatura (one call: download the page, then extract the text). Choose a site that isn't paywalled, such as the BBC, the Guardian or AP.
Or fall back to a public article saved as a .txt file in data/.
Either way, the case where only a stub comes back is your "source contains no usable text" error. Check the length after cleaning and stop with a clear message if it's below a threshold (say 500 characters).
2. Make the run reproducible. Today's headlines will be different tomorrow, when the instructor runs it. So save what you fetched, for example to data/source_article.json with the title, URL, date and full text, and have the app read from that file. Add a --refresh option that fetches a new article. This makes the run repeatable and covers the "source file is missing" case.

3. Audio is the optional step, so build it last.

Get article → podcast script .md working end to end first. Commit that. Then add audio.
For the two voices, use OpenAI tts-1 with two different voices, one per host (e.g. onyx for HOST_A and nova for HOST_B). Make one TTS call per line, then join the clips with pydub. That's the same code as your Week 1 voices loop, saved to a file with export() instead of play().
Pitfalls: pydub needs ffmpeg installed (brew install ffmpeg), so check it with which ffmpeg and list it in the README setup. Wrap the TTS call in try/except so that if it fails, the script still gets saved.
Your decisions table (draft — change it to match your choices)
Decision	Suggested answer
Source	One news article chosen through NewsAPI, full text extracted from its URL, saved to data/
Content task	Turn the article into a two-host podcast discussion
Audience	You choose, e.g. "busy commuters who want a 3-minute news brief"
Artifact	Podcast script, plus an optional MP3
Output format	Markdown with every line starting HOST_A: or HOST_B:; an MP3 in output/
LLM provider/model	Your choice: OpenAI (one key covers both the LLM and TTS) or Cohere from Day 4
Context method	Direct injection
Why	One article is about 3–8k characters, which fits easily in the context window. Retrieval would add complexity and time without any benefit, and one call keeps the cost low.
Limitation	Full-text extraction fails on paywalled or JavaScript-heavy sites; it relies on a single source with no fact cross-check
Prompt design
Here's what the prompt needs to cover, so you can write it yourself:

Role: two podcast hosts with clear personalities (e.g. one explains, one asks questions).
Audience and length: a target word count. 150 words is about one minute of audio, which also controls TTS cost.
Grounding rule: use only facts from the article. When a host doesn't know something, they say "the article doesn't say."
Strict format: every line starts with HOST_A: or HOST_B:, with no stage directions. This makes the "output doesn't match format" check easy in code: every line that isn't blank must match that pattern, and both speakers must appear.
Next step
Fill in the audience and provider in the table above. Then do the scaffold block: .gitignore (with .env), .env.example (OPENAI_API_KEY, NEWS_API_KEY), and requirements.txt (requests, python-dotenv, trafilatura, openai, pydub). After that, write source_loader.py, which fetches one article, extracts the full text, saves it to data/, and prints the title, URL and character count.

How you'll know it works: the printed character count is in the thousands, not about 200.

Paste the output (or the code) here and I'll review it.

Checklist
 Decisions table filled (audience and provider still open)
 .gitignore, .env.example, requirements.txt
 Article fetched with full text and saved to data/
 Cleaning, plus the length check for empty text
 Two-host prompt
 LLM call with failure handling
 HOST_A/HOST_B format check; script saved to output/
 app.py runs end to end, then commit
 (Optional) Two-voice MP3
 README documentation; clean-venv run works
 No secrets in the repo
 Demo rehearsed