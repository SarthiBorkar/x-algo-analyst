"""
Engagement scoring engine for X posts.
Predicts the 18 engagement signals using LLM with algorithm knowledge.
"""

import os
import logging
from typing import Optional
from pathlib import Path

from src.models.post import Post, MediaType
from src.models.response import EngagementPredictions
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class EngagementScorer:
    """
    Estimates engagement probabilities for X posts based on algorithm patterns.
    Uses LLM with X algorithm knowledge to predict the 18 engagement signals.
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize the scorer with LLM client and algorithm knowledge.

        Args:
            llm_client: Optional LLM client. Creates new one if not provided.
        """
        self.llm = llm_client or LLMClient()
        self.algorithm_context = self._load_algorithm_knowledge()
        logger.info("EngagementScorer initialized")

    def _load_algorithm_knowledge(self) -> str:
        """Load the X algorithm knowledge base from file."""
        knowledge_path = Path(__file__).parent.parent.parent / "knowledge" / "algorithm_guide.md"

        if knowledge_path.exists():
            with open(knowledge_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            logger.warning("Algorithm knowledge file not found, using minimal context")
            return self._get_minimal_context()

    def _get_minimal_context(self) -> str:
        """Fallback algorithm knowledge if file not found."""
        return """
        # X Algorithm Quick Reference

        ## Primary Signals (ordered by impact)
        1. P(favorite) - HIGHEST weight - User likes the post
        2. P(reply) - HIGH weight - Drives conversations
        3. P(repost) - HIGH weight - Content amplification
        4. P(quote) - MEDIUM weight - Engagement with context
        5. P(dwell) - MEDIUM weight - Content quality signal

        ## Negative Signals (penalties)
        - P(not_interested) - Reduces reach
        - P(block_author) - Heavy penalty
        - P(mute_author) - Heavy penalty
        - P(report) - Severe penalty

        ## Content Best Practices
        - Hook in first line (captures attention)
        - Questions drive replies
        - Media boosts engagement (especially video/images)
        - Optimal length: 71-280 characters for quick engagement
        - 1-2 hashtags maximum (>3 is spam)
        - Clear value proposition
        """

    def _build_scoring_prompt(self, post: Post) -> str:
        """Build the prompt for engagement prediction."""
        media_info = f"{post.media_type.value}" if post.media_type != MediaType.NONE else "None"

        prompt = f"""You are an expert on the X (Twitter) recommendation algorithm. Analyze this post and predict engagement probabilities for all 18 algorithm signals.

POST CONTENT:
\"\"\"
{post.content}
\"\"\"

MEDIA: {media_info}
IS_THREAD: {post.is_thread}

Based on the X algorithm's ranking system, estimate the probability (0.0 to 1.0) for each engagement signal:

POSITIVE SIGNALS:
- p_favorite: Likelihood user will like (PRIMARY ranking signal)
- p_reply: Likelihood user will reply
- p_repost: Likelihood user will repost
- p_quote: Likelihood user will quote tweet
- p_click: Likelihood user will click
- p_profile_click: Likelihood user visits author profile
- p_video_view: Video quality view (null if no video)
- p_photo_expand: Photo expansion (null if no image)
- p_share: General share action
- p_dwell: Extended viewing time
- p_follow_author: Likelihood to follow author

NEGATIVE SIGNALS:
- p_not_interested: Mark as not interested
- p_block_author: Block the author
- p_mute_author: Mute the author
- p_report: Report the post

Consider:
1. Content quality and value proposition
2. Engagement hooks (questions, CTAs)
3. Media presence and type
4. Post length and formatting
5. Potential red flags (spam patterns, excessive hashtags, inflammatory tone)

Respond with ONLY a JSON object in this exact format:
{{
    "p_favorite": 0.0-1.0,
    "p_reply": 0.0-1.0,
    "p_repost": 0.0-1.0,
    "p_quote": 0.0-1.0,
    "p_click": 0.0-1.0,
    "p_profile_click": 0.0-1.0,
    "p_video_view": 0.0-1.0 or null,
    "p_photo_expand": 0.0-1.0 or null,
    "p_share": 0.0-1.0,
    "p_dwell": 0.0-1.0,
    "p_follow_author": 0.0-1.0,
    "p_not_interested": 0.0-1.0,
    "p_block_author": 0.0-1.0,
    "p_mute_author": 0.0-1.0,
    "p_report": 0.0-1.0
}}"""

        return prompt

    def score_post(self, post: Post) -> EngagementPredictions:
        """
        Analyze a post and return predicted engagement probabilities.

        Args:
            post: The post to analyze

        Returns:
            EngagementPredictions with estimated probabilities for all 18 signals

        Raises:
            Exception: If LLM fails to generate valid predictions
        """
        try:
            prompt = self._build_scoring_prompt(post)

            messages = [
                {
                    "role": "system",
                    "content": f"You are an expert on the X algorithm. Use this knowledge:\n\n{self.algorithm_context[:4000]}"  # Limit context size
                },
                {"role": "user", "content": prompt},
            ]

            logger.info("Generating engagement predictions...")
            result = self.llm.generate_json(messages, max_retries=3)

            predictions_data = result["content"]
            logger.info(f"Predictions generated successfully with {result['provider']}")

            # Handle video/photo nulls based on media type
            if post.media_type != MediaType.VIDEO:
                predictions_data["p_video_view"] = None
            if post.media_type not in [MediaType.IMAGE, MediaType.GIF]:
                predictions_data["p_photo_expand"] = None

            return EngagementPredictions(**predictions_data)

        except Exception as e:
            logger.error(f"Failed to score post: {e}")
            raise

    def calculate_weighted_score(self, predictions: EngagementPredictions) -> float:
        """
        Calculate the weighted algorithmic score (0-100 scale).

        Weighting based on X algorithm analysis:
        - Favorites: HIGHEST weight (primary signal)
        - Replies/Reposts: HIGH weight
        - Dwell/Quotes/Clicks: MEDIUM weight
        - Negative signals: PENALTY weights

        Args:
            predictions: Engagement predictions

        Returns:
            Weighted score on 0-100 scale
        """
        # Positive signal weights (these boost the score)
        positive_score = (
            predictions.p_favorite * 10.0  # PRIMARY signal
            + predictions.p_reply * 8.0  # High engagement
            + predictions.p_repost * 8.0  # Amplification
            + predictions.p_quote * 5.0  # Engaged sharing
            + predictions.p_dwell * 6.0  # Quality indicator
            + predictions.p_click * 4.0
            + predictions.p_profile_click * 3.0
            + predictions.p_share * 4.0
            + predictions.p_follow_author * 3.0
        )

        # Add media signals if present
        if predictions.p_video_view is not None:
            positive_score += predictions.p_video_view * 7.0
        if predictions.p_photo_expand is not None:
            positive_score += predictions.p_photo_expand * 5.0

        # Negative signal penalties (these hurt the score)
        negative_penalty = (
            predictions.p_not_interested * 15.0
            + predictions.p_block_author * 25.0
            + predictions.p_mute_author * 20.0
            + predictions.p_report * 30.0
        )

        # Calculate final score
        raw_score = positive_score - negative_penalty

        # Normalize to 0-100 scale
        # Theoretical max positive: ~65 (all signals at 1.0)
        # We scale to make typical good posts score 70-90
        normalized = (raw_score / 70.0) * 100

        # Clamp to 0-100
        final_score = max(0.0, min(100.0, normalized))

        logger.debug(
            f"Score calculation: positive={positive_score:.2f}, "
            f"penalty={negative_penalty:.2f}, final={final_score:.2f}"
        )

        return round(final_score, 1)

    def get_grade(self, score: float) -> str:
        """
        Convert numeric score to letter grade.

        Args:
            score: Numeric score (0-100)

        Returns:
            Letter grade (A+ to F)
        """
        if score >= 95:
            return "A+"
        elif score >= 90:
            return "A"
        elif score >= 85:
            return "A-"
        elif score >= 80:
            return "B+"
        elif score >= 75:
            return "B"
        elif score >= 70:
            return "B-"
        elif score >= 65:
            return "C+"
        elif score >= 60:
            return "C"
        elif score >= 55:
            return "C-"
        elif score >= 50:
            return "D"
        else:
            return "F"
