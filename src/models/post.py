"""
Post data models for X Algo Analyst.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class MediaType(str, Enum):
    """Supported media types for X posts."""
    IMAGE = "image"
    VIDEO = "video"
    GIF = "gif"
    POLL = "poll"
    NONE = "none"


class Post(BaseModel):
    """
    X (Twitter) post data model.
    """
    content: str = Field(
        ...,
        description="The text content of the post",
        min_length=1,
        max_length=25000,  # X's limit for long posts
    )
    media_type: MediaType = Field(
        default=MediaType.NONE,
        description="Type of media attached to the post",
    )
    is_thread: bool = Field(
        default=False,
        description="Whether this is part of a thread",
    )
    hashtags: Optional[List[str]] = Field(
        default=None,
        description="List of hashtags in the post",
    )
    mentions: Optional[List[str]] = Field(
        default=None,
        description="List of mentioned usernames",
    )
    urls: Optional[List[str]] = Field(
        default=None,
        description="List of URLs in the post",
    )

    class Config:
        json_schema_extra = {
            "example": {
                "content": "Just shipped a new AI feature that analyzes code quality in real-time! What do you think? 🚀",
                "media_type": "image",
                "is_thread": False,
            }
        }


class PostAnalysis(BaseModel):
    """
    Detailed analysis of post structure and content.
    """
    character_count: int
    word_count: int
    hashtag_count: int
    mention_count: int
    url_count: int
    has_question: bool
    has_cta: bool  # Call to action
    has_emoji: bool
    sentiment_tone: str  # positive, neutral, negative, controversial
    reading_level: str  # simple, moderate, complex
    spam_risk: str  # low, medium, high
