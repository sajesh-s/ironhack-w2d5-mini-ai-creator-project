# Unit tests for the script checker and writer (no API calls).
import output_writer as ow

ARTICLE = {
    "title": "Test Article",
    "source": "Test Source",
    "url": "https://example.com/a",
    "published_at": "2026-12-09T21:17:22Z",
}


def make_script(phrase_line: str = "HOST_A: The article doesn't say who the partners are.",
                turns: int = 10) -> str:
    """Build an alternating script with one grounding line in the middle."""
    lines = []
    for n in range(turns):
        host = "HOST_A" if n % 2 == 0 else "HOST_B"
        lines.append(f"{host}: This is spoken line number {n} with several words in it.")
    lines.insert(turns // 2, phrase_line)
    return "\n\n".join(lines)


class TestValidateScript:
    def test_valid_script_passes(self):
        errors, _ = ow.validate_script(make_script(), target_words=100)
        assert errors == []

    def test_markdown_bold_prefix_fails(self):
        script = make_script().replace("HOST_A:", "**HOST_A:**", 1)
        errors, _ = ow.validate_script(script, target_words=100)
        assert any("has no HOST_A:/HOST_B: prefix" in e for e in errors)

    def test_missing_grounding_phrase_fails(self):
        script = make_script(phrase_line="HOST_A: They work with aerospace firms.")
        errors, _ = ow.validate_script(script, target_words=100)
        assert any("grounding moment" in e for e in errors)

    def test_phrase_from_host_b_does_not_count(self):
        script = make_script(phrase_line="HOST_B: So the article doesn't say who they are?")
        errors, _ = ow.validate_script(script, target_words=100)
        assert any("grounding moment" in e for e in errors)

    def test_curly_apostrophe_is_accepted(self):
        script = make_script(phrase_line="HOST_A: The article doesn\u2019t say.")
        errors, _ = ow.validate_script(script, target_words=100)
        assert errors == []

    def test_only_one_host_fails(self):
        script = "\n".join(["HOST_A: the article doesn't say."] * 9)
        errors, _ = ow.validate_script(script, target_words=100)
        assert any("Both hosts" in e for e in errors)

    def test_short_script_fails(self):
        errors, _ = ow.validate_script("HOST_A: the article doesn't say.\nHOST_B: ok.", target_words=100)
        assert any("expected at least" in e for e in errors)

    def test_word_count_outside_range_is_only_a_warning(self):
        errors, warnings = ow.validate_script(make_script(), target_words=1000)
        assert errors == []
        assert any("words; target is about 1000" in w for w in warnings)


class TestCleanScript:
    def test_code_fences_are_removed(self):
        fenced = "```text\n" + make_script() + "\n```"
        cleaned = ow.clean_script(fenced)
        assert "```" not in cleaned
        assert ow.validate_script(cleaned, target_words=100)[0] == []

    def test_none_becomes_empty_string(self):
        assert ow.clean_script(None) == ""


class TestSaveScript:
    def test_save_script_writes_header_and_only_host_lines(self, tmp_path):
        path = ow.save_script(make_script(), ARTICLE, "gpt-4o-mini", path=tmp_path / "out" / "script.md")
        text = path.read_text(encoding="utf-8")
        assert text.startswith("# Test Article — AI News Podcast")
        assert "https://example.com/a" in text
        assert "gpt-4o-mini" in text
        assert "## Script" in text
        body = text.split("## Script", 1)[1]
        spoken = [line for line in body.splitlines() if line.strip()]
        assert spoken and all(line.startswith(("HOST_A:", "HOST_B:")) for line in spoken)
        assert text.endswith("\n")

    def test_save_invalid_script_keeps_errors_and_output(self, tmp_path):
        path = ow.save_invalid_script("bad output", ["Line 1 has no prefix"], path=tmp_path / "bad.md")
        text = path.read_text(encoding="utf-8")
        assert "Line 1 has no prefix" in text
        assert "bad output" in text
