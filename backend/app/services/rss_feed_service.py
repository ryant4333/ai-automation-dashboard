"""
RSS Feed Service for Content Curation System

This service handles fetching and parsing RSS feeds from various sources.
Returns ContentArticle objects (unsaved) for the caller to persist.
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

import feedparser

from app.models.content_articles import ContentArticle

# Configure logging
logger = logging.getLogger(__name__)


class RSSFeedService:
    """Service for fetching and parsing RSS feeds"""

    # RSS feed sources
    FEEDS = {
        "huggingface_daily": "https://rsshub.app/huggingface/daily-papers",
        "networkchuck_youtube": "https://rsshub.app/youtube/user/@networkchuck",
        # Add more feeds here as we expand
        # "substack_tech": "https://...",
    }

    def __init__(self):
        """Initialize RSS Feed Service."""
        self.feeds = self.FEEDS.copy()

    def add_feed(self, name: str, url: str):
        """Add a new RSS feed source"""
        self.feeds[name] = url

    def fetch_feed(self, feed_name: str) -> feedparser.FeedParserDict:
        """
        Fetch and parse an RSS feed by name

        Args:
            feed_name: Name of the feed from FEEDS dict

        Returns:
            Parsed feed object

        Raises:
            ValueError: If feed_name not found
        """
        if feed_name not in self.feeds:
            raise ValueError(
                f"Feed '{feed_name}' not found. Available feeds: {list(self.feeds.keys())}"
            )

        url = self.feeds[feed_name]
        logger.info(f"Fetching feed: {feed_name} from {url}")

        # Add User-Agent header to avoid 403 errors
        feed = feedparser.parse(
            url,
            agent="FeedReader/1.0 (compatible; AI Content Curator)",
        )

        if feed.bozo:  # bozo=True means there was an error parsing
            logger.warning(f"Feed parsing error for {feed_name}: {feed.bozo_exception}")

        return feed

    def parse_articles(
        self, feed: feedparser.FeedParserDict, source_name: str
    ) -> List[ContentArticle]:
        """
        Parse feed entries into ContentArticle objects (unsaved).

        Args:
            feed: Parsed feed from feedparser
            source_name: Name of the source (for tracking)

        Returns:
            List of ContentArticle objects (not yet saved to database)
        """
        articles = []

        for entry in feed.entries:
            try:
                # Parse publication date
                pub_date = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    pub_date = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                    pub_date = datetime(*entry.updated_parsed[:6])
                else:
                    pub_date = datetime.now()

                # Create ContentArticle object (unsaved)
                article = ContentArticle(
                    url=entry.link,
                    title=entry.title,
                    source=source_name,
                    published_date=pub_date,
                    description=entry.get("description", entry.get("summary", "")),
                    authors=entry.get("author", None),
                    guid=entry.get("id", entry.link),
                )

                articles.append(article)

            except Exception as e:
                logger.error(f"Error parsing entry: {e}")
                logger.debug(f"Entry data: {entry}")
                continue

        return articles

    def fetch_articles(self, feed_name: str) -> List[ContentArticle]:
        """
        Convenience method: Fetch and parse articles in one call.

        Args:
            feed_name: Name of the feed

        Returns:
            List of ContentArticle objects (unsaved)
        """
        feed = self.fetch_feed(feed_name)
        articles = self.parse_articles(feed, feed_name)
        logger.info(f"Fetched {len(articles)} articles from {feed_name}")
        return articles

    def fetch_all_feeds(self) -> Dict[str, List[ContentArticle]]:
        """
        Fetch articles from all configured feeds.

        Returns:
            Dictionary mapping feed name to list of ContentArticle objects (unsaved)
        """
        all_articles = {}

        for feed_name in self.feeds.keys():
            try:
                articles = self.fetch_articles(feed_name)
                all_articles[feed_name] = articles
            except Exception as e:
                logger.error(f"Error fetching feed {feed_name}: {e}")
                all_articles[feed_name] = []

        return all_articles
