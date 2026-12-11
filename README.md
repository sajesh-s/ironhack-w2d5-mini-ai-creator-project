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

_To be completed in Step 12._

## Output

_To be completed in Step 12._

## Error handling

_To be completed in Step 11._
