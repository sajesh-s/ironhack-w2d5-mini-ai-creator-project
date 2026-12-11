# Unit tests for the audio step's parsing and pre-checks (no API calls, no audio made).
from pathlib import Path

import audio

SCRIPT = """# Title — AI News Podcast

- **Source:** Test — https://example.com

## Script

HOST_A: Hello and welcome.

HOST_B: What is this about?
"""


def test_parse_turns_reads_only_host_lines():
    turns = audio.parse_turns(SCRIPT)
    assert turns == [("HOST_A", "Hello and welcome."), ("HOST_B", "What is this about?")]


def test_each_host_has_a_different_voice():
    assert audio.VOICES["HOST_A"] != audio.VOICES["HOST_B"]


def test_missing_script_returns_none_without_api_call(tmp_path, capsys):
    assert audio.make_podcast_audio(script_path=tmp_path / "missing.md") is None
    assert "Script not found" in capsys.readouterr().out


def test_missing_ffmpeg_returns_none(tmp_path, monkeypatch, capsys):
    script = tmp_path / "s.md"
    script.write_text(SCRIPT, encoding="utf-8")
    monkeypatch.setattr(audio.shutil, "which", lambda name: None)
    assert audio.make_podcast_audio(script_path=script) is None
    assert "ffmpeg is not installed" in capsys.readouterr().out
