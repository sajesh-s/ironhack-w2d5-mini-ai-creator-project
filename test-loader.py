# Unit tests for the source loader, using mocks to avoid live network requests.
import json
from unittest.mock import Mock, patch

import pytest

import source_loader


# Cover API key handling, request failures, and normalized successful responses.
class TestSearchArticles:
    """Test NewsAPI article search."""

    @patch("source_loader.requests.get")
    def test_search_articles_returns_metadata(self, mock_get, monkeypatch):
        """Return normalized article metadata from a successful response."""
        # Arrange a successful NewsAPI response with one invalid URL to skip.
        monkeypatch.setenv("NEWS_API_KEY", "test-api-key")
        mock_response = Mock()
        mock_response.json.return_value = {
            "status": "ok",
            "articles": [
                {
                    "title": "Test Article",
                    "source": {"name": "Test Source"},
                    "url": "https://example.com/article",
                    "publishedAt": "2026-01-19T12:00:00Z",
                },
                {"title": "Article without URL", "url": None},
            ],
        }
        mock_get.return_value = mock_response

        # Act by searching, then check the returned fields and request arguments.
        articles = source_loader.search_articles("AI", page_size=5)

        assert articles == [
            {
                "title": "Test Article",
                "source": "Test Source",
                "url": "https://example.com/article",
                "published_at": "2026-01-19T12:00:00Z",
            }
        ]
        mock_get.assert_called_once_with(
            source_loader.NEWS_API_URL,
            headers={"X-Api-Key": "test-api-key"},
            params={
                "q": "AI",
                "language": "en",
                "sortBy": "publishedAt",
                "pageSize": 5,
                "searchIn": "title,description",
                "domains": source_loader.DEFAULT_DOMAINS,
            },
            timeout=source_loader.REQUEST_TIMEOUT,
        )

    def test_search_articles_without_api_key(self, monkeypatch, capsys):
        """Return an empty list and explain when the key is missing."""
        # Remove the key so the function exits before contacting NewsAPI.
        monkeypatch.delenv("NEWS_API_KEY", raising=False)

        assert source_loader.search_articles() == []
        assert "NEWS_API_KEY is missing" in capsys.readouterr().out

    @patch("source_loader.requests.get")
    def test_search_articles_request_failure(self, mock_get, monkeypatch, capsys):
        """Return an empty list when the NewsAPI request fails."""
        # Simulate a connection failure from the HTTP client.
        monkeypatch.setenv("NEWS_API_KEY", "test-api-key")
        mock_get.side_effect = source_loader.requests.exceptions.ConnectionError(
            "connection failed"
        )

        assert source_loader.search_articles() == []
        assert "NewsAPI request failed" in capsys.readouterr().out

    @patch("source_loader.requests.get")
    def test_search_articles_api_error(self, mock_get, monkeypatch, capsys):
        """Return an empty list when NewsAPI reports an application-level error."""
        # Simulate an HTTP-success response containing a NewsAPI error payload.
        monkeypatch.setenv("NEWS_API_KEY", "test-api-key")
        mock_response = Mock()
        mock_response.json.return_value = {
            "status": "error",
            "message": "Invalid API key",
        }
        mock_get.return_value = mock_response

        assert source_loader.search_articles() == []
        assert "Invalid API key" in capsys.readouterr().out


# Isolate text extraction from the external article websites.
class TestExtractFullText:
    """Test article page text extraction."""

    @patch("source_loader.trafilatura.extract")
    @patch("source_loader.trafilatura.fetch_url")
    def test_extract_full_text(self, mock_fetch_url, mock_extract):
        """Fetch the page and return the extracted text."""
        # Provide fake HTML and the text that the extractor should return.
        mock_fetch_url.return_value = "<html>article page</html>"
        mock_extract.return_value = "Full article text"

        text = source_loader.extract_full_text("https://example.com/article")

        assert text == "Full article text"
        mock_fetch_url.assert_called_once_with("https://example.com/article")
        mock_extract.assert_called_once_with("<html>article page</html>")

    @patch("source_loader.trafilatura.fetch_url", return_value=None)
    def test_extract_full_text_when_download_fails(self, mock_fetch_url):
        """Return None when the page cannot be downloaded."""
        assert source_loader.extract_full_text("https://example.com/article") is None
        mock_fetch_url.assert_called_once()


# Check text normalization, inspection summaries, and the minimum-length rule.
class TestSourceCleaning:
    """Test source inspection, cleanup, and usable-text validation."""

    def test_clean_source_text_removes_noise_and_normalizes_spacing(self):
        """Collapse whitespace and drop boilerplate and short leftover lines."""
        # Include repeated spaces, blank lines, boilerplate, and a short leftover.
        text = (
            "  This   is an article paragraph with enough content.  \n"
            "\n\nAdvertisement\nSubscribe to our newsletter\nx\n\n"
            "Another paragraph contains useful article information.  "
        )

        cleaned = source_loader.clean_source_text(text)

        assert cleaned == (
            "This is an article paragraph with enough content.\n\n"
            "Another paragraph contains useful article information."
        )

    def test_inspect_and_clean_source_prints_summaries(self, capsys):
        """Return a cleaned copy after printing before and after summaries."""
        article = {
            "title": "Test Article",
            "source": "Test Source",
            "url": "https://example.com/article",
            "text": "This is a sufficiently long article paragraph for testing.\n\nAdvertisement",
        }

        # Inspect using a small threshold so this focused sample is usable.
        result = source_loader.inspect_and_clean_source(article, min_chars=20)

        assert result["text"] == "This is a sufficiently long article paragraph for testing."
        assert article["text"].endswith("Advertisement")
        output = capsys.readouterr().out
        assert "Before cleaning source:" in output
        assert "After cleaning source:" in output
        assert "Title      : Test Article" in output
        assert "Source     : Test Source" in output
        assert "URL        : https://example.com/article" in output
        assert "Words      :" in output
        assert "Paragraphs :" in output

    def test_inspect_and_clean_source_rejects_unusable_text(self, capsys):
        """Raise a clear error when cleanup leaves too little text."""
        article = {"text": "Subscribe to our newsletter\nshort"}

        # Confirm that text removed by cleanup triggers the actionable error.
        with pytest.raises(ValueError, match=r"Source has no usable text \(0 chars\).*--refresh"):
            source_loader.inspect_and_clean_source(article, min_chars=20)

        assert "After cleaning source:" in capsys.readouterr().out


# Verify candidate iteration and JSON persistence without changing project data.
class TestFetchAndSave:
    """Test selecting and saving an article with enough extracted text."""

    @patch("source_loader.extract_full_text")
    @patch("source_loader.search_articles")
    def test_fetch_and_save_tries_until_text_is_long_enough(
        self, mock_search, mock_extract, monkeypatch, tmp_path
    ):
        """Skip short text and save the first candidate meeting the minimum."""
        # Redirect output to a temporary directory and lower the test threshold.
        output_path = tmp_path / "data" / "source_article.json"
        monkeypatch.setattr(source_loader, "SOURCE_PATH", output_path)
        monkeypatch.setattr(source_loader, "MIN_CHARS", 10)
        mock_search.return_value = [
            {"title": "Short", "source": "Source A", "url": "https://example.com/short",
             "published_at": "2026-01-19"},
            {"title": "Usable", "source": "Source B", "url": "https://example.com/usable",
             "published_at": "2026-01-20"},
        ]
        mock_extract.side_effect = ["too short", "This article is long enough."]

        # The first candidate is too short, so the second one should be saved.
        article = source_loader.fetch_and_save("AI")

        assert article["title"] == "Usable"
        assert article["text"] == "This article is long enough."
        assert article["fetched_at"]
        assert json.loads(output_path.read_text(encoding="utf-8")) == article
        assert mock_extract.call_count == 2

    @patch("source_loader.search_articles", return_value=[])
    def test_fetch_and_save_without_candidates(self, mock_search, capsys):
        """Return None when search finds no candidates."""
        # No candidates means no extraction or save attempt.
        assert source_loader.fetch_and_save() is None
        mock_search.assert_called_once()
        assert capsys.readouterr().out == ""

    @patch("source_loader.extract_full_text", return_value="short")
    @patch("source_loader.search_articles")
    def test_fetch_and_save_when_no_candidate_has_enough_text(
        self, mock_search, mock_extract, monkeypatch, tmp_path, capsys
    ):
        """Return None and report the outcome when all extracted text is too short."""
        # Keep this failure case isolated from the project's real source file.
        monkeypatch.setattr(source_loader, "SOURCE_PATH", tmp_path / "source.json")
        monkeypatch.setattr(source_loader, "MIN_CHARS", 10)
        mock_search.return_value = [
            {"title": "Short", "source": "Test Source", "url": "https://example.com/short",
             "published_at": "2026-01-19"}
        ]

        assert source_loader.fetch_and_save() is None
        assert not (tmp_path / "source.json").exists()
        assert "No candidate had usable full text" in capsys.readouterr().out
        mock_extract.assert_called_once()


# Verify loading, cleaning, and clear errors for saved source files.
class TestLoadSource:
    """Test loading the saved source article."""

    def test_load_source_cleans_article(self, tmp_path, capsys):
        """Load, inspect, and clean the saved article."""
        # Save raw text with boilerplate, then verify load_source returns clean text.
        article = {
            "title": "Test Article",
            "text": "This is enough article text to pass the check.\n\nAdvertisement",
        }
        path = tmp_path / "source_article.json"
        path.write_text(json.dumps(article), encoding="utf-8")

        loaded = source_loader.load_source(path, min_chars=10)

        assert loaded["title"] == "Test Article"
        assert loaded["text"] == "This is enough article text to pass the check."
        assert "Before cleaning source:" in capsys.readouterr().out

    def test_load_source_missing_file(self, tmp_path):
        """Raise a clear error when the source file does not exist."""
        # Use a unique path to exercise the missing-source recovery message.
        path = tmp_path / "missing.json"

        with pytest.raises(FileNotFoundError, match="Source file not found"):
            source_loader.load_source(path)

    def test_load_source_with_no_usable_text(self, tmp_path):
        """Raise the usable-text error for a saved article that cleans to empty."""
        # Save text that becomes empty after boilerplate and short-line removal.
        path = tmp_path / "source_article.json"
        path.write_text(json.dumps({"text": "Advertisement\nshort"}), encoding="utf-8")

        with pytest.raises(ValueError, match="Source has no usable text"):
            source_loader.load_source(path, min_chars=10)


if __name__ == "__main__":
    # Allow this test file to run directly as well as through the pytest command.
    pytest.main([__file__, "-v"])
