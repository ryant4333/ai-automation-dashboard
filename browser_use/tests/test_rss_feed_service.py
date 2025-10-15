"""
Unit tests for RSS Feed Service

Tests cover:
- Feed fetching and parsing
- Article data structure
- Error handling
- Multiple feed sources
"""

import pytest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
import feedparser

from Services.rss_feed_service import RSSFeedService, Article


class TestArticle:
    """Tests for Article dataclass"""

    def test_article_creation(self):
        """Test creating an Article instance"""
        article = Article(
            url="https://arxiv.org/abs/2410.12345",
            title="Test Paper Title",
            source="huggingface_daily",
            published_date=datetime(2025, 10, 15),
            abstract="This is a test abstract",
            authors="John Doe, Jane Smith",
            guid="https://arxiv.org/abs/2410.12345",
        )

        assert article.url == "https://arxiv.org/abs/2410.12345"
        assert article.title == "Test Paper Title"
        assert article.source == "huggingface_daily"
        assert article.abstract == "This is a test abstract"
        assert article.authors == "John Doe, Jane Smith"

    def test_article_generate_id(self):
        """Test that generate_id creates consistent hashes"""
        article1 = Article(
            url="https://arxiv.org/abs/2410.12345",
            title="Test Paper",
            source="test",
            published_date=datetime.now(),
            abstract="Test",
        )

        article2 = Article(
            url="https://arxiv.org/abs/2410.12345",
            title="Different Title",
            source="test",
            published_date=datetime.now(),
            abstract="Different abstract",
        )

        # Same URL should generate same ID
        assert article1.generate_id() == article2.generate_id()

        article3 = Article(
            url="https://arxiv.org/abs/2410.99999",
            title="Test Paper",
            source="test",
            published_date=datetime.now(),
            abstract="Test",
        )

        # Different URL should generate different ID
        assert article1.generate_id() != article3.generate_id()

    def test_article_optional_fields(self):
        """Test that optional fields can be None"""
        article = Article(
            url="https://example.com/article",
            title="Test",
            source="test",
            published_date=datetime.now(),
            abstract="Test abstract",
        )

        assert article.authors is None
        assert article.guid is None


class TestRSSFeedService:
    """Tests for RSSFeedService class"""

    def test_service_initialization(self):
        """Test that service initializes with default feeds"""
        service = RSSFeedService()

        assert "huggingface_daily" in service.feeds
        assert service.feeds["huggingface_daily"] == "https://rsshub.app/huggingface/daily-papers"

    def test_add_feed(self):
        """Test adding a new feed source"""
        service = RSSFeedService()
        service.add_feed("test_feed", "https://example.com/feed")

        assert "test_feed" in service.feeds
        assert service.feeds["test_feed"] == "https://example.com/feed"

    def test_fetch_feed_invalid_name(self):
        """Test that fetching invalid feed name raises ValueError"""
        service = RSSFeedService()

        with pytest.raises(ValueError) as exc_info:
            service.fetch_feed("nonexistent_feed")

        assert "Feed 'nonexistent_feed' not found" in str(exc_info.value)

    @patch("feedparser.parse")
    def test_fetch_feed_success(self, mock_parse):
        """Test successful feed fetching"""
        # Mock feedparser response
        mock_feed = MagicMock()
        mock_feed.bozo = False
        mock_feed.entries = []
        mock_parse.return_value = mock_feed

        service = RSSFeedService()
        feed = service.fetch_feed("huggingface_daily")

        assert feed is not None
        assert feed.bozo is False
        mock_parse.assert_called_once_with("https://rsshub.app/huggingface/daily-papers")

    @patch("feedparser.parse")
    def test_fetch_feed_with_error(self, mock_parse, capsys):
        """Test feed fetching with parsing error"""
        # Mock feedparser response with error
        mock_feed = MagicMock()
        mock_feed.bozo = True
        mock_feed.bozo_exception = Exception("Parse error")
        mock_feed.entries = []
        mock_parse.return_value = mock_feed

        service = RSSFeedService()
        feed = service.fetch_feed("huggingface_daily")

        # Should still return feed but print warning
        assert feed is not None
        captured = capsys.readouterr()
        assert "Warning: Feed parsing error" in captured.out

    def test_parse_articles_empty_feed(self):
        """Test parsing an empty feed"""
        service = RSSFeedService()

        mock_feed = MagicMock()
        mock_feed.entries = []

        articles = service.parse_articles(mock_feed, "test_source")

        assert articles == []

    def test_parse_articles_with_entries(self):
        """Test parsing feed with entries"""
        service = RSSFeedService()

        # Create mock feed entry
        mock_entry = MagicMock()
        mock_entry.link = "https://arxiv.org/abs/2410.12345"
        mock_entry.title = "Test Paper Title"
        mock_entry.id = "https://arxiv.org/abs/2410.12345"
        mock_entry.published_parsed = (2025, 10, 15, 10, 30, 0, 0, 0, 0)

        # Mock the get method properly
        def mock_get(key, default=""):
            if key == "description":
                return "Test abstract content"
            elif key == "author":
                return "John Doe"
            return default

        mock_entry.get = mock_get

        mock_feed = MagicMock()
        mock_feed.entries = [mock_entry]

        articles = service.parse_articles(mock_feed, "test_source")

        assert len(articles) == 1
        assert articles[0].title == "Test Paper Title"
        assert articles[0].url == "https://arxiv.org/abs/2410.12345"
        assert articles[0].source == "test_source"
        assert articles[0].abstract == "Test abstract content"
        assert articles[0].authors == "John Doe"
        assert articles[0].published_date == datetime(2025, 10, 15, 10, 30, 0)

    def test_parse_articles_missing_published_date(self):
        """Test parsing article without published_parsed"""
        service = RSSFeedService()

        mock_entry = MagicMock()
        mock_entry.link = "https://example.com/article"
        mock_entry.title = "Test"
        mock_entry.id = "test-id"
        mock_entry.published_parsed = None
        mock_entry.updated_parsed = None

        # Mock hasattr to return False for published_parsed and updated_parsed
        def mock_hasattr(obj, attr):
            if attr in ["published_parsed", "updated_parsed"]:
                return False
            return hasattr(obj, attr)

        mock_feed = MagicMock()
        mock_feed.entries = [mock_entry]

        with patch("builtins.hasattr", side_effect=mock_hasattr):
            articles = service.parse_articles(mock_feed, "test_source")

        assert len(articles) == 1
        # Should use current time as fallback
        assert articles[0].published_date is not None

    def test_parse_articles_with_summary_fallback(self):
        """Test that 'summary' is used if 'description' is missing"""
        service = RSSFeedService()

        mock_entry = MagicMock()
        mock_entry.link = "https://example.com/article"
        mock_entry.title = "Test"
        mock_entry.summary = "Summary content"
        mock_entry.id = "test-id"
        mock_entry.published_parsed = (2025, 10, 15, 10, 30, 0, 0, 0, 0)

        # Mock get to return summary when description not found
        def mock_get(key, default=""):
            if key == "description":
                return mock_entry.summary
            elif key == "author":
                return None
            return default

        mock_entry.get = mock_get

        mock_feed = MagicMock()
        mock_feed.entries = [mock_entry]

        articles = service.parse_articles(mock_feed, "test_source")

        assert len(articles) == 1
        assert articles[0].abstract == "Summary content"

    def test_parse_articles_handles_exceptions(self, capsys):
        """Test that parsing errors are handled gracefully"""
        service = RSSFeedService()

        # Create entry that will raise exception
        mock_entry = MagicMock()
        mock_entry.link = Mock(side_effect=Exception("Parse error"))

        mock_feed = MagicMock()
        mock_feed.entries = [mock_entry]

        articles = service.parse_articles(mock_feed, "test_source")

        # Should return empty list and print error
        assert articles == []
        captured = capsys.readouterr()
        assert "Error parsing entry" in captured.out

    @patch("Services.rss_feed_service.RSSFeedService.fetch_feed")
    @patch("Services.rss_feed_service.RSSFeedService.parse_articles")
    def test_fetch_articles(self, mock_parse, mock_fetch):
        """Test the convenience method fetch_articles"""
        service = RSSFeedService()

        mock_feed = MagicMock()
        mock_fetch.return_value = mock_feed

        mock_articles = [
            Article(
                url="https://example.com/1",
                title="Article 1",
                source="test",
                published_date=datetime.now(),
                abstract="Abstract 1",
            )
        ]
        mock_parse.return_value = mock_articles

        articles = service.fetch_articles("huggingface_daily")

        assert len(articles) == 1
        assert articles[0].title == "Article 1"
        mock_fetch.assert_called_once_with("huggingface_daily")
        mock_parse.assert_called_once_with(mock_feed, "huggingface_daily")

    @patch("Services.rss_feed_service.RSSFeedService.fetch_articles")
    def test_fetch_all_feeds(self, mock_fetch_articles):
        """Test fetching from all configured feeds"""
        service = RSSFeedService()

        # Mock articles for different feeds
        def fetch_side_effect(feed_name):
            if feed_name == "huggingface_daily":
                return [
                    Article(
                        url="https://example.com/1",
                        title="HF Article",
                        source=feed_name,
                        published_date=datetime.now(),
                        abstract="Test",
                    )
                ]
            return []

        mock_fetch_articles.side_effect = fetch_side_effect

        all_articles = service.fetch_all_feeds()

        assert "huggingface_daily" in all_articles
        assert len(all_articles["huggingface_daily"]) == 1
        assert all_articles["huggingface_daily"][0].title == "HF Article"

    @patch("Services.rss_feed_service.RSSFeedService.fetch_articles")
    def test_fetch_all_feeds_handles_errors(self, mock_fetch_articles, capsys):
        """Test that fetch_all_feeds handles errors gracefully"""
        service = RSSFeedService()

        # Make fetch_articles raise exception
        mock_fetch_articles.side_effect = Exception("Network error")

        all_articles = service.fetch_all_feeds()

        # Should return empty list for failed feeds
        assert all_articles["huggingface_daily"] == []
        captured = capsys.readouterr()
        assert "Error fetching feed" in captured.out


class TestRSSFeedServiceIntegration:
    """Integration tests (require network access)"""

    @pytest.mark.integration
    def test_fetch_real_huggingface_feed(self):
        """Test fetching actual Hugging Face feed (requires internet)"""
        service = RSSFeedService()
        articles = service.fetch_articles("huggingface_daily")

        # Should have some articles
        assert len(articles) > 0

        # Check article structure
        first_article = articles[0]
        assert first_article.title is not None
        assert first_article.url is not None
        assert first_article.source == "huggingface_daily"
        assert first_article.published_date is not None
        assert first_article.abstract is not None

    @pytest.mark.integration
    def test_article_ids_are_unique(self):
        """Test that article IDs are generated correctly"""
        service = RSSFeedService()
        articles = service.fetch_articles("huggingface_daily")

        ids = [article.generate_id() for article in articles[:10]]

        # All IDs should be unique (assuming different URLs)
        assert len(ids) == len(set(ids))

    @pytest.mark.integration
    def test_fetch_all_feeds_integration(self):
        """Test fetching all feeds (integration)"""
        service = RSSFeedService()
        all_articles = service.fetch_all_feeds()

        # Should have entries for each feed
        assert "huggingface_daily" in all_articles
        # Each feed should have a list of articles
        for feed_name, articles in all_articles.items():
            assert isinstance(articles, list)
            for article in articles:
                assert isinstance(article, Article)
