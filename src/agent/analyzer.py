"""
Post content analyzer for X Algo Analyst.
Analyzes post structure and identifies optimization opportunities.
"""

import re
import logging
from typing import List, Tuple

from src.models.post import Post, PostAnalysis

logger = logging.getLogger(__name__)


class PostAnalyzer:
    """
    Analyzes post structure and content for algorithmic optimization.
    Extracts features that influence ranking without using LLM.
    """

    def __init__(self):
        """Initialize the post analyzer."""
        logger.info("PostAnalyzer initialized")

    def analyze(self, post: Post) -> PostAnalysis:
        """
        Extract features that influence algorithmic ranking.

        Args:
            post: The post to analyze

        Returns:
            PostAnalysis with extracted features
        """
        content = post.content

        # Basic metrics
        char_count = len(content)
        word_count = len(content.split())

        # Extract hashtags
        hashtags = re.findall(r'#\w+', content)
        hashtag_count = len(hashtags)

        # Extract mentions
        mentions = re.findall(r'@\w+', content)
        mention_count = len(mentions)

        # Extract URLs
        url_pattern = r'https?://\S+|www\.\S+'
        urls = re.findall(url_pattern, content)
        url_count = len(urls)

        # Detect questions
        has_question = '?' in content

        # Detect call-to-action patterns
        has_cta = self._detect_cta(content)

        # Detect emojis
        has_emoji = self._has_emoji(content)

        # Analyze sentiment/tone
        sentiment_tone = self._analyze_tone(content)

        # Determine reading level
        reading_level = self._reading_level(word_count, char_count)

        # Assess spam risk
        spam_risk = self._assess_spam_risk(
            hashtag_count, mention_count, url_count, content
        )

        analysis = PostAnalysis(
            character_count=char_count,
            word_count=word_count,
            hashtag_count=hashtag_count,
            mention_count=mention_count,
            url_count=url_count,
            has_question=has_question,
            has_cta=has_cta,
            has_emoji=has_emoji,
            sentiment_tone=sentiment_tone,
            reading_level=reading_level,
            spam_risk=spam_risk,
        )

        logger.debug(f"Post analysis complete: {word_count} words, {hashtag_count} hashtags")
        return analysis

    def _detect_cta(self, content: str) -> bool:
        """Detect call-to-action phrases."""
        cta_patterns = [
            r'\bcheck out\b',
            r'\bclick\b',
            r'\bvisit\b',
            r'\blearn more\b',
            r'\bsign up\b',
            r'\bjoin\b',
            r'\bshare\b',
            r'\breply\b',
            r'\bcomment\b',
            r'\bthoughts\?',
            r'\bwhat do you think\b',
            r'\blet me know\b',
            r'\bdrop\b.*\bbelow\b',
            r'\btag\b',
            r'\bfollow\b',
        ]

        content_lower = content.lower()
        return any(re.search(pattern, content_lower) for pattern in cta_patterns)

    def _has_emoji(self, content: str) -> bool:
        """Detect if content contains emojis."""
        # Basic emoji detection (matches common emoji ranges)
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map symbols
            "\U0001F1E0-\U0001F1FF"  # flags
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "]+",
            flags=re.UNICODE
        )
        return bool(emoji_pattern.search(content))

    def _analyze_tone(self, content: str) -> str:
        """
        Analyze the emotional tone of the content.

        Returns: positive, neutral, negative, or controversial
        """
        content_lower = content.lower()

        # Controversial indicators
        controversial_words = [
            'hate', 'angry', 'furious', 'outraged', 'disgusted',
            'stupid', 'idiot', 'moron', 'pathetic', 'worst',
            'terrible', 'horrible', 'awful', 'sucks'
        ]
        if any(word in content_lower for word in controversial_words):
            return "controversial"

        # Negative indicators
        negative_words = [
            'unfortunately', 'sad', 'disappointed', 'failed',
            'problem', 'issue', 'error', 'wrong', 'bad'
        ]
        negative_count = sum(1 for word in negative_words if word in content_lower)

        # Positive indicators
        positive_words = [
            'great', 'amazing', 'awesome', 'excellent', 'wonderful',
            'love', 'happy', 'excited', 'thrilled', 'fantastic',
            'success', 'win', 'congratulations', 'proud'
        ]
        positive_count = sum(1 for word in positive_words if word in content_lower)

        if positive_count > negative_count + 1:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"

    def _reading_level(self, word_count: int, char_count: int) -> str:
        """Determine reading complexity level."""
        if word_count == 0:
            return "simple"

        avg_word_length = char_count / word_count

        if avg_word_length < 4.5:
            return "simple"
        elif avg_word_length < 6.0:
            return "moderate"
        else:
            return "complex"

    def _assess_spam_risk(
        self, hashtag_count: int, mention_count: int, url_count: int, content: str
    ) -> str:
        """
        Assess spam risk based on various indicators.

        Returns: low, medium, or high
        """
        risk_score = 0

        # Excessive hashtags (>3 is spam)
        if hashtag_count > 3:
            risk_score += 2
        elif hashtag_count == 3:
            risk_score += 1

        # Excessive mentions
        if mention_count > 5:
            risk_score += 2
        elif mention_count > 3:
            risk_score += 1

        # Multiple URLs
        if url_count > 2:
            risk_score += 2
        elif url_count > 1:
            risk_score += 1

        # Spam patterns
        spam_patterns = [
            r'follow.*follow',
            r'like.*like',
            r'rt.*rt',
            r'!!!+',  # Multiple exclamation marks
            r'follow\s*back',
            r'check.*bio',
            r'link.*bio',
            r'dm.*me',
        ]

        content_lower = content.lower()
        for pattern in spam_patterns:
            if re.search(pattern, content_lower):
                risk_score += 1

        # All caps (spam indicator)
        if content.isupper() and len(content) > 10:
            risk_score += 2

        # Determine risk level
        if risk_score >= 4:
            return "high"
        elif risk_score >= 2:
            return "medium"
        else:
            return "low"

    def identify_issues(self, analysis: PostAnalysis) -> List[Tuple[str, str]]:
        """
        Flag elements that may trigger negative signals.

        Args:
            analysis: Post analysis results

        Returns:
            List of (severity, description) tuples
            Severity: critical, warning, info
        """
        issues = []

        # Excessive hashtags
        if analysis.hashtag_count > 5:
            issues.append((
                "critical",
                f"Too many hashtags ({analysis.hashtag_count}). Limit to 2-3 maximum to avoid spam signals."
            ))
        elif analysis.hashtag_count > 3:
            issues.append((
                "warning",
                f"High hashtag count ({analysis.hashtag_count}). Consider reducing to 2-3 for better engagement."
            ))

        # Spam risk
        if analysis.spam_risk == "high":
            issues.append((
                "critical",
                "High spam risk detected. Content may trigger P(not_interested), P(report), or P(mute) signals."
            ))
        elif analysis.spam_risk == "medium":
            issues.append((
                "warning",
                "Moderate spam risk. Consider making content more organic and less promotional."
            ))

        # Controversial tone
        if analysis.sentiment_tone == "controversial":
            issues.append((
                "warning",
                "Controversial/inflammatory tone detected. Risk of P(block), P(mute), or P(report) signals."
            ))

        # Too short
        if analysis.character_count < 20:
            issues.append((
                "warning",
                "Very short post. May not provide enough value or context for engagement."
            ))

        # Too long
        if analysis.character_count > 500:
            issues.append((
                "info",
                "Long post. Consider breaking into a thread or adding strong hook to maintain dwell time."
            ))

        # Missing engagement elements
        if not analysis.has_question and not analysis.has_cta:
            issues.append((
                "info",
                "No clear engagement hook (question or CTA). Adding one could boost P(reply)."
            ))

        # URL without context
        if analysis.url_count > 0 and analysis.word_count < 10:
            issues.append((
                "warning",
                "URL with minimal context. Add value proposition to avoid P(not_interested)."
            ))

        return issues
