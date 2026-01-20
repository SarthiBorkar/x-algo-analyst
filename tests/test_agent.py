"""
Tests for X Algo Analyst agent components.
"""

import pytest
from unittest.mock import Mock, patch

from src.models.post import Post, MediaType
from src.models.response import EngagementPredictions
from src.agent.scorer import EngagementScorer
from src.agent.analyzer import PostAnalyzer
from src.agent.advisor import PostAdvisor


class TestPostAnalyzer:
    """Test the PostAnalyzer component."""

    def setup_method(self):
        """Setup test fixtures."""
        self.analyzer = PostAnalyzer()

    def test_extracts_hashtags(self):
        """Test hashtag extraction."""
        post = Post(content="Check out #AI and #MachineLearning trends")
        analysis = self.analyzer.analyze(post)

        assert analysis.hashtag_count == 2

    def test_extracts_mentions(self):
        """Test mention extraction."""
        post = Post(content="Shoutout to @user1 and @user2 for the great work!")
        analysis = self.analyzer.analyze(post)

        assert analysis.mention_count == 2

    def test_identifies_questions(self):
        """Test question detection."""
        post = Post(content="What's your favorite programming language?")
        analysis = self.analyzer.analyze(post)

        assert analysis.has_question is True

    def test_identifies_cta(self):
        """Test call-to-action detection."""
        post = Post(content="Check out this amazing tool! Share your thoughts below.")
        analysis = self.analyzer.analyze(post)

        assert analysis.has_cta is True

    def test_detects_emojis(self):
        """Test emoji detection."""
        post = Post(content="Just launched something awesome! 🚀🎉")
        analysis = self.analyzer.analyze(post)

        assert analysis.has_emoji is True

    def test_spam_risk_high_hashtags(self):
        """Test spam detection for excessive hashtags."""
        post = Post(content="#follow #like #rt #share #viral #trending check this out!")
        analysis = self.analyzer.analyze(post)

        assert analysis.spam_risk in ["medium", "high"]

    def test_spam_risk_low_organic(self):
        """Test spam detection for organic content."""
        post = Post(content="Just finished an interesting project on machine learning. The results were surprising!")
        analysis = self.analyzer.analyze(post)

        assert analysis.spam_risk == "low"

    def test_controversial_tone_detection(self):
        """Test controversial tone detection."""
        post = Post(content="Everyone who disagrees with me is an idiot!")
        analysis = self.analyzer.analyze(post)

        assert analysis.sentiment_tone == "controversial"

    def test_positive_tone_detection(self):
        """Test positive tone detection."""
        post = Post(content="This is amazing! I love how this project turned out. Excellent work!")
        analysis = self.analyzer.analyze(post)

        assert analysis.sentiment_tone == "positive"

    def test_identifies_issues_excessive_hashtags(self):
        """Test issue identification for excessive hashtags."""
        post = Post(content="#tag1 #tag2 #tag3 #tag4 #tag5 #tag6 content")
        analysis = self.analyzer.analyze(post)
        issues = self.analyzer.identify_issues(analysis)

        # Should flag excessive hashtags
        assert any("hashtag" in issue[1].lower() for issue in issues)
        assert any(severity == "critical" for severity, _ in issues)


class TestEngagementScorer:
    """Test the EngagementScorer component."""

    def test_calculate_weighted_score_high_engagement(self):
        """Test score calculation for high engagement predictions."""
        scorer = EngagementScorer()

        predictions = EngagementPredictions(
            p_favorite=0.8,
            p_reply=0.7,
            p_repost=0.6,
            p_quote=0.5,
            p_click=0.6,
            p_profile_click=0.3,
            p_video_view=None,
            p_photo_expand=0.7,
            p_share=0.5,
            p_dwell=0.7,
            p_follow_author=0.2,
            p_not_interested=0.05,
            p_block_author=0.01,
            p_mute_author=0.02,
            p_report=0.01,
        )

        score = scorer.calculate_weighted_score(predictions)

        # High engagement should score well (70+)
        assert score >= 70
        assert score <= 100

    def test_calculate_weighted_score_low_engagement(self):
        """Test score calculation for low engagement predictions."""
        scorer = EngagementScorer()

        predictions = EngagementPredictions(
            p_favorite=0.2,
            p_reply=0.1,
            p_repost=0.1,
            p_quote=0.05,
            p_click=0.2,
            p_profile_click=0.1,
            p_video_view=None,
            p_photo_expand=None,
            p_share=0.1,
            p_dwell=0.2,
            p_follow_author=0.05,
            p_not_interested=0.3,
            p_block_author=0.1,
            p_mute_author=0.1,
            p_report=0.05,
        )

        score = scorer.calculate_weighted_score(predictions)

        # Low engagement with high negatives should score poorly
        assert score < 50

    def test_get_grade_mapping(self):
        """Test grade assignment for different score ranges."""
        scorer = EngagementScorer()

        assert scorer.get_grade(95) == "A+"
        assert scorer.get_grade(90) == "A"
        assert scorer.get_grade(80) == "B+"
        assert scorer.get_grade(70) == "B-"
        assert scorer.get_grade(60) == "C"
        assert scorer.get_grade(50) == "D"
        assert scorer.get_grade(40) == "F"


class TestPostAdvisor:
    """Test the PostAdvisor component."""

    def test_identify_strengths_high_favorite(self):
        """Test strength identification for high favorite probability."""
        advisor = PostAdvisor()

        predictions = EngagementPredictions(
            p_favorite=0.8,
            p_reply=0.4,
            p_repost=0.3,
            p_quote=0.2,
            p_click=0.5,
            p_profile_click=0.2,
            p_video_view=None,
            p_photo_expand=None,
            p_share=0.3,
            p_dwell=0.5,
            p_follow_author=0.1,
            p_not_interested=0.05,
            p_block_author=0.01,
            p_mute_author=0.01,
            p_report=0.01,
        )

        analysis = Mock()
        analysis.has_question = True
        analysis.spam_risk = "low"

        post = Post(content="Great content!", media_type=MediaType.IMAGE)

        strengths = advisor.identify_strengths(predictions, analysis, post)

        # Should identify high likability and visual enhancement
        assert len(strengths) >= 2
        assert any("likability" in s.lower() or "value" in s.lower() for s in strengths)

    def test_identify_weaknesses_low_reply(self):
        """Test weakness identification for low reply probability."""
        advisor = PostAdvisor()

        predictions = EngagementPredictions(
            p_favorite=0.5,
            p_reply=0.1,  # Low
            p_repost=0.3,
            p_quote=0.2,
            p_click=0.4,
            p_profile_click=0.2,
            p_video_view=None,
            p_photo_expand=None,
            p_share=0.2,
            p_dwell=0.4,
            p_follow_author=0.1,
            p_not_interested=0.1,
            p_block_author=0.02,
            p_mute_author=0.02,
            p_report=0.01,
        )

        analysis = Mock()
        analysis.has_question = False
        analysis.has_cta = False
        analysis.spam_risk = "low"

        post = Post(content="Just sharing.", media_type=MediaType.NONE)

        weaknesses = advisor.identify_weaknesses(predictions, analysis, post)

        # Should identify low reply and missing engagement hook
        assert len(weaknesses) >= 1
        assert any("conversation" in w.lower() or "reply" in w.lower() for w in weaknesses)

    def test_fallback_recommendations_no_question(self):
        """Test fallback recommendation generation for missing question."""
        advisor = PostAdvisor()

        predictions = EngagementPredictions(
            p_favorite=0.5,
            p_reply=0.2,  # Low, triggers question recommendation
            p_repost=0.3,
            p_quote=0.2,
            p_click=0.4,
            p_profile_click=0.2,
            p_video_view=None,
            p_photo_expand=None,
            p_share=0.3,
            p_dwell=0.5,
            p_follow_author=0.1,
            p_not_interested=0.1,
            p_block_author=0.02,
            p_mute_author=0.02,
            p_report=0.01,
        )

        analysis = Mock()
        analysis.has_question = False
        analysis.has_cta = False
        analysis.spam_risk = "low"
        analysis.sentiment_tone = "neutral"

        post = Post(content="Interesting insight", media_type=MediaType.NONE)

        recommendations = advisor._generate_fallback_recommendations(
            post, predictions, analysis
        )

        # Should recommend adding a question
        assert len(recommendations) >= 2
        assert any("question" in rec.description.lower() for rec in recommendations)

    def test_generate_explanation_high_score(self):
        """Test explanation generation for high score."""
        advisor = PostAdvisor()

        predictions = Mock()
        predictions.p_favorite = 0.8
        predictions.p_reply = 0.6
        predictions.p_dwell = 0.7
        predictions.p_not_interested = 0.05

        analysis = Mock()
        analysis.spam_risk = "low"
        analysis.has_question = True

        explanation = advisor.generate_explanation(85.0, predictions, analysis)

        assert "excellent" in explanation.lower()
        assert len(explanation) > 50  # Should be descriptive


class TestIntegration:
    """Integration tests for complete workflow."""

    def test_high_quality_post_workflow(self):
        """Test complete analysis workflow for a high-quality post."""
        # Create a high-quality post
        post = Post(
            content="🚀 Just launched our new AI code analyzer! It detects bugs 10x faster than manual review. What's your biggest code review pain point? Drop a comment! 👇",
            media_type=MediaType.IMAGE,
            is_thread=False,
        )

        # Analyze structure
        analyzer = PostAnalyzer()
        analysis = analyzer.analyze(post)

        # Verify analysis
        assert analysis.has_emoji is True
        assert analysis.has_question is True
        assert analysis.has_cta is True
        assert analysis.spam_risk == "low"

    def test_spam_post_workflow(self):
        """Test complete analysis workflow for a spam-like post."""
        # Create a spam-like post
        post = Post(
            content="#follow #like #RT #share #viral Check out my link!!! CLICK NOW!!!",
            media_type=MediaType.NONE,
            is_thread=False,
        )

        # Analyze structure
        analyzer = PostAnalyzer()
        analysis = analyzer.analyze(post)

        # Verify spam detection
        assert analysis.hashtag_count > 3
        assert analysis.spam_risk in ["medium", "high"]

        # Check issues
        issues = analyzer.identify_issues(analysis)
        assert len(issues) >= 2
        assert any(severity in ["critical", "warning"] for severity, _ in issues)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
