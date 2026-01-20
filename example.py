#!/usr/bin/env python3
"""
Example usage of X Algo Analyst programmatically.
Run this script to see how the agent analyzes posts.
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from src.models.post import Post, MediaType
from src.agent.scorer import EngagementScorer
from src.agent.analyzer import PostAnalyzer
from src.agent.advisor import PostAdvisor
from src.utils.llm_client import LLMClient


def analyze_post(content: str, media_type: MediaType = MediaType.NONE):
    """
    Analyze a post and print the results.

    Args:
        content: Post text content
        media_type: Optional media type
    """
    print(f"\n{'='*80}")
    print(f"ANALYZING POST:")
    print(f"{'='*80}")
    print(f"{content}")
    print(f"Media: {media_type.value}")
    print(f"{'='*80}\n")

    # Create post
    post = Post(content=content, media_type=media_type)

    # Initialize components
    llm_client = LLMClient()
    scorer = EngagementScorer(llm_client)
    analyzer = PostAnalyzer()
    advisor = PostAdvisor(llm_client)

    # Analyze structure
    print("📊 Analyzing structure...")
    analysis = analyzer.analyze(post)
    print(f"   ✓ {analysis.character_count} characters, {analysis.word_count} words")
    print(f"   ✓ {analysis.hashtag_count} hashtags, Spam risk: {analysis.spam_risk}")
    print(f"   ✓ Has question: {analysis.has_question}, Has CTA: {analysis.has_cta}")

    # Score engagement
    print("\n🎯 Scoring engagement probabilities...")
    predictions = scorer.score_post(post)
    score = scorer.calculate_weighted_score(predictions)
    grade = scorer.get_grade(score)

    print(f"   ✓ P(favorite): {predictions.p_favorite:.2f}")
    print(f"   ✓ P(reply): {predictions.p_reply:.2f}")
    print(f"   ✓ P(repost): {predictions.p_repost:.2f}")
    print(f"   ✓ P(dwell): {predictions.p_dwell:.2f}")
    print(f"   ✓ Negative risk: {predictions.p_not_interested:.2f}")

    # Calculate score
    print(f"\n🏆 SCORE: {score}/100 ({grade})")

    # Generate recommendations
    print("\n💡 Generating recommendations...")
    recommendations = advisor.generate_recommendations(
        post, predictions, analysis, score
    )

    # Format response
    response = advisor.format_response(
        post=post,
        score=score,
        grade=grade,
        predictions=predictions,
        analysis=analysis,
        recommendations=recommendations,
        provider_used="example",
    )

    # Print results
    print("\n" + "="*80)
    print("ANALYSIS RESULTS")
    print("="*80)

    print(f"\n📈 Score: {response.score}/100 ({response.grade})")

    print(f"\n✅ STRENGTHS:")
    for i, strength in enumerate(response.strengths, 1):
        print(f"   {i}. {strength}")

    if response.weaknesses:
        print(f"\n⚠️  WEAKNESSES:")
        for i, weakness in enumerate(response.weaknesses, 1):
            print(f"   {i}. {weakness}")

    print(f"\n💡 RECOMMENDATIONS:")
    for i, rec in enumerate(response.recommendations, 1):
        print(f"   {i}. [{rec.impact.upper()}] {rec.title}")
        print(f"      {rec.description}")

    print(f"\n📝 EXPLANATION:")
    print(f"   {response.explanation}")

    print("\n" + "="*80 + "\n")


def main():
    """Run example analyses."""
    # Load environment
    load_dotenv()

    # Check for API keys
    if not any([
        os.getenv("ANTHROPIC_API_KEY"),
        os.getenv("OPENAI_API_KEY"),
        os.getenv("GROQ_API_KEY"),
        os.getenv("PERPLEXITY_API_KEY"),
    ]):
        print("❌ No API keys configured in .env file!")
        print("Please add at least one API key and try again.")
        sys.exit(1)

    print("🚀 X Algo Analyst - Example Usage")
    print("="*80)

    # Example 1: High-quality post
    print("\nExample 1: HIGH-QUALITY POST")
    analyze_post(
        content="🚀 Just shipped our new AI code analyzer! Detects bugs 10x faster than manual review. What's your biggest code review pain point? Drop a comment! 👇",
        media_type=MediaType.IMAGE,
    )

    # Example 2: Spam-like post
    print("\nExample 2: SPAM-LIKE POST")
    analyze_post(
        content="#follow #like #RT #share #viral Check out my link!!! CLICK NOW!!!",
        media_type=MediaType.NONE,
    )

    # Example 3: Simple post
    print("\nExample 3: SIMPLE POST (Room for Improvement)")
    analyze_post(
        content="New blog post is live.",
        media_type=MediaType.NONE,
    )


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
