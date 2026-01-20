"""
Response data models for X Algo Analyst API.
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class EngagementPredictions(BaseModel):
    """
    Predicted engagement probabilities for all 18 X algorithm signals.
    All probabilities are on a 0-1 scale.
    """
    # Positive signals (boost ranking)
    p_favorite: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Probability of user liking the post (PRIMARY signal)",
    )
    p_reply: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of user replying"
    )
    p_repost: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of user reposting"
    )
    p_quote: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of user quote tweeting"
    )
    p_click: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of user clicking through"
    )
    p_profile_click: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of user visiting author profile"
    )
    p_video_view: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Probability of quality video view (if video present)",
    )
    p_photo_expand: Optional[float] = Field(
        None, ge=0.0, le=1.0, description="Probability of photo expansion"
    )
    p_share: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of general share action"
    )
    p_dwell: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of extended dwell time"
    )
    p_follow_author: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of following the author"
    )

    # Negative signals (hurt ranking)
    p_not_interested: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of marking as not interested"
    )
    p_block_author: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of blocking the author"
    )
    p_mute_author: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of muting the author"
    )
    p_report: float = Field(
        ..., ge=0.0, le=1.0, description="Probability of reporting the post"
    )


class Recommendation(BaseModel):
    """A single actionable recommendation."""
    type: str = Field(
        ...,
        description="Type of recommendation: content, structure, media, engagement, risk",
    )
    title: str = Field(..., description="Short recommendation title")
    description: str = Field(..., description="Detailed recommendation explanation")
    impact: str = Field(
        ..., description="Expected impact: high, medium, low"
    )


class AnalysisResponse(BaseModel):
    """
    Complete analysis response for a post.
    """
    # Overall scoring
    score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Overall algorithmic score (0-100)",
    )
    grade: str = Field(
        ...,
        description="Letter grade: A+ (90-100), A (80-89), B (70-79), C (60-69), D (50-59), F (<50)",
    )

    # Detailed predictions
    predictions: EngagementPredictions = Field(
        ..., description="Engagement probability predictions"
    )

    # Analysis summary
    strengths: List[str] = Field(
        ...,
        description="2-3 key strengths of the post",
        min_length=2,
        max_length=5,
    )
    weaknesses: List[str] = Field(
        ...,
        description="2-3 key weaknesses of the post",
        min_length=0,
        max_length=5,
    )

    # Actionable recommendations
    recommendations: List[Recommendation] = Field(
        ...,
        description="2-5 specific, actionable recommendations",
        min_length=2,
        max_length=5,
    )

    # Detailed explanation
    explanation: str = Field(
        ...,
        description="Brief explanation of the score and key factors",
    )

    # Metadata
    provider_used: Optional[str] = Field(
        None, description="LLM provider that generated this analysis"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "score": 78.5,
                "grade": "B",
                "predictions": {
                    "p_favorite": 0.65,
                    "p_reply": 0.42,
                    "p_repost": 0.38,
                    "p_quote": 0.25,
                    "p_click": 0.55,
                    "p_profile_click": 0.18,
                    "p_video_view": None,
                    "p_photo_expand": 0.62,
                    "p_share": 0.30,
                    "p_dwell": 0.58,
                    "p_follow_author": 0.12,
                    "p_not_interested": 0.08,
                    "p_block_author": 0.02,
                    "p_mute_author": 0.03,
                    "p_report": 0.01,
                },
                "strengths": [
                    "Strong visual element (image) boosts engagement",
                    "Question format drives replies effectively",
                    "Clear value proposition in first line",
                ],
                "weaknesses": [
                    "Could benefit from a more specific call-to-action",
                    "Emoji usage might reduce perceived professionalism",
                ],
                "recommendations": [
                    {
                        "type": "engagement",
                        "title": "Add specific CTA",
                        "description": "Replace generic 'What do you think?' with 'Drop your experience in the comments' for higher reply rate",
                        "impact": "medium",
                    },
                    {
                        "type": "content",
                        "title": "Strengthen hook",
                        "description": "Lead with the benefit: 'Stop wasting time on code reviews' hooks attention before the feature announcement",
                        "impact": "high",
                    },
                ],
                "explanation": "This post scores well (B grade) due to strong visual content and engagement format. The question drives replies and the clear value prop captures attention. However, the CTA could be more specific to maximize reply probability.",
                "provider_used": "groq",
            }
        }


class ComparisonResponse(BaseModel):
    """
    Response for comparing multiple post versions.
    """
    analyses: List[AnalysisResponse] = Field(
        ..., description="Analysis for each post version"
    )
    ranking: List[int] = Field(
        ..., description="Indices of posts ranked by score (best first)"
    )
    recommendation: str = Field(
        ..., description="Which version to use and why"
    )
