"""
RSS Feed Service for Content Curation System

This service handles fetching and parsing RSS feeds from various sources.
Currently supports: Hugging Face Daily Papers
"""

import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional

import feedparser


@dataclass
class Article:
    """Data structure for a parsed article"""

    url: str
    title: str
    source: str
    published_date: datetime
    abstract: str
    authors: Optional[str] = None
    guid: Optional[str] = None

    def generate_id(self) -> str:
        """Generate a unique ID based on URL"""
        return hashlib.md5(self.url.encode()).hexdigest()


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
        print(f"Fetching feed: {feed_name} from {url}")

        # Add User-Agent header to avoid 403 errors
        feed = feedparser.parse(
            url,
            agent="FeedReader/1.0 (compatible; AI Content Curator)",
        )

        if feed.bozo:  # bozo=True means there was an error parsing
            print(f"Warning: Feed parsing error: {feed.bozo_exception}")

        return feed

    def parse_articles(self, feed: feedparser.FeedParserDict, source_name: str) -> List[Article]:
        """
        Parse feed entries into Article objects

        Args:
            feed: Parsed feed from feedparser
            source_name: Name of the source (for tracking)

        Returns:
            List of Article objects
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

                # Extract fields
                article = Article(
                    url=entry.link,
                    title=entry.title,
                    source=source_name,
                    published_date=pub_date,
                    abstract=entry.get("description", entry.get("summary", "")),
                    authors=entry.get("author", None),
                    guid=entry.get("id", entry.link),
                )

                articles.append(article)

            except Exception as e:
                print(f"Error parsing entry: {e}")
                print(f"Entry data: {entry}")
                continue

        return articles

    def fetch_articles(self, feed_name: str) -> List[Article]:
        """
        Convenience method: Fetch and parse articles in one call

        Args:
            feed_name: Name of the feed

        Returns:
            List of Article objects
        """
        feed = self.fetch_feed(feed_name)
        articles = self.parse_articles(feed, feed_name)
        print(f"Fetched {len(articles)} articles from {feed_name}")
        return articles

    def fetch_all_feeds(self) -> Dict[str, List[Article]]:
        """
        Fetch articles from all configured feeds

        Returns:
            Dictionary mapping feed name to list of articles
        """
        all_articles = {}

        for feed_name in self.feeds.keys():
            try:
                articles = self.fetch_articles(feed_name)
                all_articles[feed_name] = articles
            except Exception as e:
                print(f"Error fetching feed {feed_name}: {e}")
                all_articles[feed_name] = []

        return all_articles


if __name__ == "__main__":
    # Test the RSS feed service
    print("Testing RSS Feed Service")
    print("=" * 50)

    service = RSSFeedService()
    # articles = service.fetch_articles("huggingface_daily")
    articles = service.fetch_all_feeds()

    print(f"\nTotal articles fetched: {len(articles)}")
    print("\nSample articles (first 3):")
    print("-" * 50)

    for i, article in enumerate(articles[:3], 1):
        print(f"\n{i}. {article.title}")
        print(f"   URL: {article.url}")
        print(f"   Published: {article.published_date}")
        print(f"   Authors: {article.authors}")
        print(f"   Abstract: {article.abstract[:150]}...")
        print(f"   ID: {article.generate_id()}")
