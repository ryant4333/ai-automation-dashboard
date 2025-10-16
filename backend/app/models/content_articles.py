"""
Content Article Model

Stores articles from RSS feeds and other content sources.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Index
from sqlalchemy.sql import func
from datetime import datetime
import hashlib
from typing import Optional

from app.core.database import Base


class ContentArticle(Base):
    """
    Content article model for storing parsed articles from RSS feeds and web scraping.

    This model is designed to:
    - Store articles from multiple sources (RSS, web scraping, APIs)
    - Track metadata for AI processing (scoring, tagging, summarization)
    - Support deduplication via url and guid
    - Enable querying by source, date, and processing status
    """

    __tablename__ = "content_articles"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Core Content Fields
    url = Column(String, unique=True, nullable=False, index=True)  # Unique URL for deduplication
    title = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)  # Article summary/abstract

    # Metadata
    source = Column(
        String, nullable=False, index=True
    )  # e.g., "huggingface_daily", "networkchuck_youtube"
    authors = Column(String, nullable=True)  # Comma-separated author names
    guid = Column(String, unique=True, nullable=True, index=True)  # RSS GUID for deduplication

    # Dates
    published_date = Column(
        DateTime(timezone=True), nullable=False, index=True
    )  # When article was published
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )  # When scraped
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    # AI Processing Fields (for future use)
    score = Column(Integer, nullable=True)  # AI-generated relevance score
    tags = Column(Text, nullable=True)  # JSON array of extracted tags
    # summary = Column(Text, nullable=True)  # AI-generated summary
    # processed_at = Column(DateTime(timezone=True), nullable=True)  # When AI processed

    # Indexes for common queries
    __table_args__ = (
        Index(
            "idx_source_published", "source", "published_date"
        ),  # Query articles by source and date
        Index("idx_published_date_desc", published_date.desc()),  # Latest articles first
    )

    def generate_id(self) -> str:
        """Generate a unique ID hash based on URL (useful for deduplication checks)"""
        return hashlib.md5(self.url.encode()).hexdigest()

    def __repr__(self):
        return (
            f"<ContentArticle(id={self.id}, title='{self.title[:50]}...', source='{self.source}')>"
        )
