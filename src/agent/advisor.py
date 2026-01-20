"""
Post recommendation advisor for X Algo Analyst.
Generates actionable recommendations based on predictions and analysis.
"""

import logging
from typing import List, Optional

from src.models.post import Post, MediaType, PostAnalysis
from src.models.response import (
    EngagementPredictions,
    Recommendation,
    AnalysisResponse,
)
from src.utils.llm_client import LLMClient

logger = logging.getLogger(__name__)


class PostAdvisor:
    """
    Generates actionable recommendations for post optimization.
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        """
        Initialize the advisor.

        Args:
            llm_client: Optional LLM client for generating recommendations
        """
        self.llm = llm_client or LLMClient()
        logger.info("PostAdvisor initialized")

    def generate_recommendations(
        self,
        post: Post,
        predictions: EngagementPredictions,
        analysis: PostAnalysis,
        score: float,
    ) -> List[Recommendation]:
        """
        Generate 2-5 specific, actionable recommendations.

        Args:
            post: The original post
            predictions: Engagement predictions
            analysis: Post structure analysis
            score: Overall algorithmic score

        Returns:
            List of Recommendation objects
        """
        try:
            prompt = self._build_recommendation_prompt(
                post, predictions, analysis, score
            )

            messages = [
                {
                    "role": "system",
                    "content": "You are an expert X (Twitter) optimization advisor. Generate specific, actionable recommendations to improve post performance."
                },
                {"role": "user", "content": prompt},
            ]

            result = self.llm.generate_json(messages, max_retries=3)
            recommendations_data = result["content"]

            # Parse recommendations
            recommendations = []
            for rec_data in recommendations_data.get("recommendations", []):
                recommendations.append(Recommendation(**rec_data))

            logger.info(f"Generated {len(recommendations)} recommendations")
            return recommendations[:5]  # Limit to 5

        except Exception as e:
            logger.error(f"Failed to generate recommendations: {e}")
            # Fallback to rule-based recommendations
            return self._generate_fallback_recommendations(post, predictions, analysis)

    def _build_recommendation_prompt(
        self,
        post: Post,
        predictions: EngagementPredictions,
        analysis: PostAnalysis,
        score: float,
    ) -> str:
        """Build prompt for recommendation generation."""
        return f"""Analyze this X post and generate 2-5 specific, actionable recommendations to improve its algorithmic performance.

POST:
\"\"\"{post.content}\"\"\"

CURRENT METRICS:
- Overall Score: {score}/100
- P(favorite): {predictions.p_favorite}
- P(reply): {predictions.p_reply}
- P(repost): {predictions.p_repost}
- P(dwell): {predictions.p_dwell}
- Negative risk: P(not_interested)={predictions.p_not_interested}, P(block)={predictions.p_block_author}

STRUCTURE:
- Characters: {analysis.character_count}
- Hashtags: {analysis.hashtag_count}
- Has question: {analysis.has_question}
- Has CTA: {analysis.has_cta}
- Tone: {analysis.sentiment_tone}
- Spam risk: {analysis.spam_risk}

Generate 2-5 recommendations that:
1. Address the biggest weaknesses
2. Are specific and actionable
3. Focus on boosting key engagement signals (favorite, reply, repost, dwell)
4. Mitigate any negative signal risks

Respond with JSON in this format:
{{
    "recommendations": [
        {{
            "type": "content|structure|media|engagement|risk",
            "title": "Short title (5-8 words)",
            "description": "Specific actionable advice with examples (20-40 words)",
            "impact": "high|medium|low"
        }}
    ]
}}"""

    def _generate_fallback_recommendations(
        self, post: Post, predictions: EngagementPredictions, analysis: PostAnalysis
    ) -> List[Recommendation]:
        """Generate rule-based recommendations as fallback."""
        recommendations = []

        # Low reply rate → add question
        if predictions.p_reply < 0.3 and not analysis.has_question:
            recommendations.append(Recommendation(
                type="engagement",
                title="Add an engaging question",
                description="End with a specific question to drive replies. Example: 'What's your experience with this?' or 'Which approach do you prefer?'",
                impact="high"
            ))

        # Low favorite rate → improve hook
        if predictions.p_favorite < 0.5:
            recommendations.append(Recommendation(
                type="content",
                title="Strengthen your opening hook",
                description="Lead with the most valuable or intriguing point in your first line to capture attention and boost P(favorite).",
                impact="high"
            ))

        # No media → suggest adding media
        if post.media_type == MediaType.NONE and len(recommendations) < 5:
            recommendations.append(Recommendation(
                type="media",
                title="Add visual content",
                description="Include an image, GIF, or video to significantly boost engagement signals across all categories.",
                impact="high"
            ))

        # Spam risk → clean up
        if analysis.spam_risk in ["high", "medium"]:
            recommendations.append(Recommendation(
                type="risk",
                title="Reduce promotional elements",
                description=f"Limit hashtags to 2, remove excessive links, and make content more conversational to avoid spam signals.",
                impact="high" if analysis.spam_risk == "high" else "medium"
            ))

        # Controversial tone → soften
        if analysis.sentiment_tone == "controversial":
            recommendations.append(Recommendation(
                type="risk",
                title="Soften controversial language",
                description="Reframe inflammatory statements as questions or observations to reduce P(block) and P(mute) risk.",
                impact="medium"
            ))

        # Missing CTA
        if not analysis.has_cta and len(recommendations) < 5:
            recommendations.append(Recommendation(
                type="engagement",
                title="Add a clear call-to-action",
                description="Include a specific ask like 'Share your thoughts below' or 'Tag someone who needs this' to drive interaction.",
                impact="medium"
            ))

        return recommendations[:5]

    def identify_strengths(
        self, predictions: EngagementPredictions, analysis: PostAnalysis, post: Post
    ) -> List[str]:
        """
        Identify 2-3 key strengths of the post.

        Args:
            predictions: Engagement predictions
            analysis: Post analysis
            post: Original post

        Returns:
            List of strength descriptions
        """
        strengths = []

        # High engagement signals
        if predictions.p_favorite >= 0.6:
            strengths.append("Strong likability - clear value proposition resonates with audience")

        if predictions.p_reply >= 0.5:
            strengths.append("Excellent conversation starter - question/topic drives engagement")

        if predictions.p_repost >= 0.5:
            strengths.append("Highly shareable content - valuable insight worth amplifying")

        if predictions.p_dwell >= 0.6:
            strengths.append("Compelling content - strong hook maintains attention")

        # Structural strengths
        if post.media_type != MediaType.NONE:
            strengths.append(f"Visual enhancement - {post.media_type.value} boosts engagement across signals")

        if analysis.has_question:
            strengths.append("Engagement-optimized - question format drives replies effectively")

        if analysis.spam_risk == "low":
            strengths.append("Authentic tone - low spam risk maintains algorithmic trust")

        # Low negative signals
        total_negative = (
            predictions.p_not_interested +
            predictions.p_block_author +
            predictions.p_mute_author +
            predictions.p_report
        )
        if total_negative < 0.15:
            strengths.append("Minimal negative risk - content unlikely to trigger blocks or mutes")

        # Return top 2-3 strengths
        return strengths[:3] if strengths else ["Post has potential for optimization"]

    def identify_weaknesses(
        self, predictions: EngagementPredictions, analysis: PostAnalysis, post: Post
    ) -> List[str]:
        """
        Identify 2-3 key weaknesses of the post.

        Args:
            predictions: Engagement predictions
            analysis: Post analysis
            post: Original post

        Returns:
            List of weakness descriptions
        """
        weaknesses = []

        # Low engagement signals
        if predictions.p_favorite < 0.4:
            weaknesses.append("Low like probability - content may lack clear value or emotional hook")

        if predictions.p_reply < 0.3:
            weaknesses.append("Weak conversation driver - missing question or controversial angle")

        if predictions.p_repost < 0.3:
            weaknesses.append("Limited shareability - lacks quotable insight or practical value")

        if predictions.p_dwell < 0.4:
            weaknesses.append("Weak attention capture - opening hook needs strengthening")

        # High negative signals
        if predictions.p_not_interested > 0.25:
            weaknesses.append("Moderate 'not interested' risk - may lack relevance or feel promotional")

        if predictions.p_block_author > 0.15 or predictions.p_mute_author > 0.15:
            weaknesses.append("Elevated block/mute risk - tone may be too aggressive or controversial")

        # Structural issues
        if analysis.spam_risk in ["high", "medium"]:
            weaknesses.append(f"Spam indicators detected ({analysis.spam_risk} risk) - excessive hashtags, links, or promotional language")

        if post.media_type == MediaType.NONE:
            weaknesses.append("No visual element - missing significant engagement boost from media")

        if not analysis.has_question and not analysis.has_cta:
            weaknesses.append("No clear engagement hook - lacks question or call-to-action")

        # Return top 2-3 weaknesses
        return weaknesses[:3] if weaknesses else []

    def generate_explanation(
        self, score: float, predictions: EngagementPredictions, analysis: PostAnalysis
    ) -> str:
        """
        Generate brief explanation of the score.

        Args:
            score: Overall score
            predictions: Engagement predictions
            analysis: Post analysis

        Returns:
            Explanation string
        """
        # Determine performance level
        if score >= 80:
            performance = "excellent"
        elif score >= 70:
            performance = "good"
        elif score >= 60:
            performance = "decent"
        elif score >= 50:
            performance = "moderate"
        else:
            performance = "needs improvement"

        # Identify primary driver
        if predictions.p_favorite >= 0.6:
            driver = "strong likability and clear value"
        elif predictions.p_reply >= 0.5:
            driver = "effective conversation starter"
        elif predictions.p_dwell >= 0.6:
            driver = "compelling content and good hook"
        else:
            driver = "baseline engagement potential"

        # Identify main issue
        if predictions.p_not_interested > 0.3:
            issue = "but faces spam/relevance concerns"
        elif analysis.spam_risk == "high":
            issue = "but has spam indicators that hurt ranking"
        elif predictions.p_favorite < 0.4:
            issue = "but lacks strong value proposition"
        else:
            issue = "with room for optimization in engagement hooks"

        explanation = (
            f"This post achieves {performance} performance (score: {score}/100) "
            f"driven by {driver}, {issue}. "
        )

        # Add key recommendation
        if not analysis.has_question and predictions.p_reply < 0.4:
            explanation += "Adding a question could significantly boost reply rates."
        elif analysis.spam_risk in ["high", "medium"]:
            explanation += "Reducing promotional elements will improve algorithmic trust."
        else:
            explanation += "Focus on strengthening the opening hook for better engagement."

        return explanation

    def format_response(
        self,
        post: Post,
        score: float,
        grade: str,
        predictions: EngagementPredictions,
        analysis: PostAnalysis,
        recommendations: List[Recommendation],
        provider_used: str,
    ) -> AnalysisResponse:
        """
        Format the complete analysis response.

        Args:
            post: Original post
            score: Calculated score
            grade: Letter grade
            predictions: Engagement predictions
            analysis: Post analysis
            recommendations: Generated recommendations
            provider_used: LLM provider that generated analysis

        Returns:
            Complete AnalysisResponse
        """
        strengths = self.identify_strengths(predictions, analysis, post)
        weaknesses = self.identify_weaknesses(predictions, analysis, post)
        explanation = self.generate_explanation(score, predictions, analysis)

        return AnalysisResponse(
            score=score,
            grade=grade,
            predictions=predictions,
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=recommendations,
            explanation=explanation,
            provider_used=provider_used,
        )
