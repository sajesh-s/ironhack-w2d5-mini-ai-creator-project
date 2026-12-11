"""Optional audio (Step 10): turn the saved podcast script into a two-voice MP3.

Reads output/podcast_script.md, makes one OpenAI TTS call per HOST_ line
(a different voice for each host), joins the clips with short pauses, and
exports output/podcast.mp3.

Run on its own with:  python audio.py
If anything fails, the script file is untouched; the run reports what went wrong.
"""
import io
import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    OpenAIError,
    RateLimitError,
)

from output_writer import SCRIPT_PATH, script_lines

AUDIO_PATH = Path("output/podcast.mp3")
TTS_MODEL = "tts-1"
VOICES = {"HOST_A": "onyx", "HOST_B": "nova"}   # explainer / curious learner
PAUSE_MS = 350                                   # silence between turns
MAX_TTS_CHARS = 4096                             # OpenAI TTS input limit per call


def parse_turns(script: str) -> list[tuple[str, str]]:
    """Return (speaker, text) pairs from the HOST_ lines only; the markdown header is ignored."""
    turns = []
    for line in script_lines(script):
        speaker, text = line.split(":", 1)
        text = text.strip()
        if text:
            turns.append((speaker, text[:MAX_TTS_CHARS]))
    return turns


def synthesize(client: OpenAI, text: str, voice: str) -> bytes:
    """One TTS call; returns MP3 bytes. Errors propagate to make_podcast_audio."""
    response = client.audio.speech.create(model=TTS_MODEL, voice=voice, input=text)
    return response.content


def make_podcast_audio(script_path: Path = SCRIPT_PATH, audio_path: Path = AUDIO_PATH) -> Path | None:
    """Build the MP3. Returns its path, or None with a clear message if audio could not be made."""
    # Check everything that can be checked BEFORE spending money on TTS calls.
    if not script_path.exists():
        print(f"✗ Script not found: {script_path}. Generate the script first (python llm_client.py).")
        return None
    if shutil.which("ffmpeg") is None:
        print("✗ ffmpeg is not installed, so the clips cannot be joined. Install it: brew install ffmpeg")
        return None

    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("✗ OPENAI_API_KEY is missing. Add it to your .env file.")
        return None

    turns = parse_turns(script_path.read_text(encoding="utf-8"))
    if not turns:
        print(f"✗ No HOST_A:/HOST_B: lines found in {script_path}.")
        return None

    # Imported here so a pydub/audioop problem only affects the optional audio step.
    from pydub import AudioSegment

    chars = sum(len(text) for _, text in turns)
    print(f"Generating audio: {len(turns)} turns, {chars} characters, voices {VOICES} …")

    client = OpenAI(api_key=api_key, max_retries=1)
    pause = AudioSegment.silent(duration=PAUSE_MS)
    episode = AudioSegment.empty()

    try:
        for n, (speaker, text) in enumerate(turns, 1):
            mp3_bytes = synthesize(client, text, VOICES[speaker])
            episode += AudioSegment.from_mp3(io.BytesIO(mp3_bytes)) + pause
            print(f"  [{n:>2}/{len(turns)}] {speaker} ✓")
    except AuthenticationError:
        print("✗ OpenAI authentication failed. Check that OPENAI_API_KEY is valid.")
        return None
    except RateLimitError:
        print("✗ OpenAI rate limit reached. Wait briefly and run python audio.py again.")
        return None
    except (APITimeoutError, APIConnectionError):
        print("✗ Could not reach OpenAI for text-to-speech. Check your network and try again.")
        return None
    except OpenAIError as error:
        print(f"✗ Text-to-speech failed: {error.__class__.__name__}.")
        return None

    audio_path.parent.mkdir(parents=True, exist_ok=True)
    episode.export(
        audio_path,
        format="mp3",
        tags={"title": "AI News Podcast", "comment": f"AI-generated voices (OpenAI {TTS_MODEL})"},
    )
    print(f"✓ Saved podcast audio to: {audio_path} ({len(episode) / 1000:.0f} seconds)")
    return audio_path


if __name__ == "__main__":
    if make_podcast_audio() is None:
        raise SystemExit(1)
