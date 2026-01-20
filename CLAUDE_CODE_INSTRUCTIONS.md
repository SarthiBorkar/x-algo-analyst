# Claude Code Instructions: X Algo Analyst Agent

## Project Overview

Build an AI-powered agent that analyzes X (Twitter) posts and predicts their algorithmic performance based on the open-sourced X recommendation algorithm. The agent should act as an expert advisor that helps content creators optimize their posts for better reach.

## Repository Structure

```
x-algo-analyst/
├── x-algorithm/              # X's open-source recommendation algorithm (reference)
│   ├── phoenix/              # ML ranking model (Grok-based transformer)
│   ├── home-mixer/           # Pipeline orchestration and scoring
│   ├── thunder/              # In-network post storage
│   └── candidate-pipeline/   # Reusable pipeline framework
├── src/
│   ├── agent/               # Core AI agent logic
│   │   ├── __init__.py
│   │   ├── analyzer.py      # Post analysis engine
│   │   ├── scorer.py        # Engagement prediction and scoring
│   │   └── advisor.py       # Recommendation generator
│   ├── models/
│   │   ├── __init__.py
│   │   ├── post.py          # Post data models
│   │   └── response.py      # Analysis response models
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI application
│   │   └── routes.py        # API endpoints
│   └── utils/
│       ├── __init__.py
│       └── parser.py        # Post content parser
├── knowledge/               # Algorithm knowledge base for agent context
│   └── algorithm_guide.md   # Condensed algorithm documentation
├── tests/
│   └── test_agent.py
├── requirements.txt
├── .env.example
└── README.md
```

## Core Algorithm Knowledge

The agent MUST be trained on these key insights from the X algorithm:

### 1. The 18 Engagement Signals

The X algorithm predicts probabilities for 18 distinct user actions:

**Positive Signals (improve ranking):**
- `P(favorite)` - Like probability (PRIMARY ranking signal)
- `P(reply)` - Reply probability
- `P(repost)` - Repost/retweet probability
- `P(quote)` - Quote tweet probability
- `P(click)` - Click-through probability
- `P(profile_click)` - Profile visit probability
- `P(video_view)` - Video quality view (if video present)
- `P(photo_expand)` - Photo expansion probability
- `P(share)` - General share action
- `P(share_dm)` - Share via direct message
- `P(share_copy_link)` - Share via copy link
- `P(dwell)` - Time spent viewing post
- `P(follow_author)` - Follow action probability
- `dwell_time` - Raw dwell time in milliseconds

**Negative Signals (hurt ranking):**
- `P(not_interested)` - User marks as not interested
- `P(block_author)` - User blocks the author
- `P(mute_author)` - User mutes the author
- `P(report)` - User reports the post

### 2. Scoring Formula

```
Final Score = Σ(positive_weight × P(positive_action)) - Σ(negative_weight × P(negative_action))
```

The weighted combination determines post ranking. P(favorite) is typically the primary signal.

### 3. Key Algorithmic Factors

1. **Engagement History Influence**: The transformer uses the viewer's last 32 engagements to personalize predictions
2. **Author Diversity Penalty**: Repeated posts from same author get exponentially decayed scores
3. **In-Network Preference**: Posts from followed accounts rank higher than out-of-network
4. **No Hand-Engineered Features**: All relevance is learned from engagement patterns
5. **Candidate Isolation**: Each post is scored independently (no batch effects)

### 4. Content Filtering

Posts are removed if they:
- Are duplicates
- Are too old (exceed age threshold)
- Are from blocked/muted accounts
- Contain muted keywords
- Are paywalled content user can't access
- Were previously seen/served
- Violate safety policies (spam/violence/etc.)

## Agent Implementation Requirements

### Phase 1: Core Scoring Engine

Create a scoring engine that analyzes post content and estimates engagement probabilities.

```python
# src/agent/scorer.py

class EngagementScorer:
    """
    Estimates engagement probabilities for X posts based on algorithm patterns.
    """

    def __init__(self, llm_client):
        self.llm = llm_client
        self.algorithm_context = self._load_algorithm_knowledge()

    def score_post(self, post_content: str, media_type: str = None) -> EngagementPredictions:
        """
        Analyze a post and return predicted engagement probabilities.

        Args:
            post_content: The text content of the post
            media_type: Optional media type (image, video, gif, poll)

        Returns:
            EngagementPredictions with estimated probabilities for all 18 signals
        """
        # Implementation using LLM with algorithm context
        pass

    def calculate_weighted_score(self, predictions: EngagementPredictions) -> float:
        """
        Calculate the weighted algorithmic score (0-100 scale).

        Weighting based on algorithm analysis:
        - Favorites: HIGH weight (primary signal)
        - Replies: MEDIUM-HIGH weight (conversation driver)
        - Reposts: MEDIUM-HIGH weight (amplification)
        - Quotes: MEDIUM weight (engagement with context)
        - Dwell time: MEDIUM weight (content quality indicator)
        - Negative signals: PENALTY weights
        """
        pass
```

### Phase 2: Post Analyzer

Parse and analyze post structure for optimization signals.

```python
# src/agent/analyzer.py

class PostAnalyzer:
    """
    Analyzes post structure and content for algorithmic optimization.
    """

    def analyze(self, post_content: str) -> PostAnalysis:
        """
        Extract features that influence algorithmic ranking.

        Features to extract:
        - Character count (ideal: 71-280 for engagement)
        - Hashtag count and placement
        - Mention count
        - URL presence
        - Media indicators
        - Question presence (drives replies)
        - Call-to-action presence
        - Thread indicators
        - Emotional tone
        - Controversial/divisive elements (risk of negative signals)
        """
        pass

    def identify_issues(self, analysis: PostAnalysis) -> List[Issue]:
        """
        Flag elements that may trigger negative signals.

        Red flags:
        - Excessive hashtags (>3)
        - External links without context
        - Aggressive/inflammatory language
        - Spam patterns
        - Clickbait without substance
        - Muted keyword patterns
        """
        pass
```

### Phase 3: Recommendation Generator

Generate actionable feedback based on analysis.

```python
# src/agent/advisor.py

class PostAdvisor:
    """
    Generates actionable recommendations for post optimization.
    """

    def generate_recommendations(
        self,
        post_content: str,
        predictions: EngagementPredictions,
        analysis: PostAnalysis
    ) -> Recommendations:
        """
        Generate 2-5 specific, actionable recommendations.

        Recommendation types:
        - Content improvements (clarity, hook, CTA)
        - Structural changes (length, formatting)
        - Media suggestions (add image/video)
        - Engagement boosters (questions, polls)
        - Risk mitigation (tone, controversial elements)
        """
        pass

    def format_response(
        self,
        score: float,
        predictions: EngagementPredictions,
        analysis: PostAnalysis,
        recommendations: List[Recommendation]
    ) -> AgentResponse:
        """
        Format the complete analysis response.

        Response structure:
        1. Overall Score (0-100) with letter grade
        2. Signal Breakdown (key engagement predictions)
        3. Strengths (what works well)
        4. Weaknesses (what may hurt performance)
        5. Recommendations (2-3 specific improvements)
        """
        pass
```

### Phase 4: FastAPI Backend

```python
# src/api/main.py

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="X Algo Analyst API")

class PostInput(BaseModel):
    content: str
    media_type: str | None = None
    is_thread: bool = False

class AnalysisResponse(BaseModel):
    score: float
    grade: str
    predictions: dict
    strengths: list[str]
    weaknesses: list[str]
    recommendations: list[str]

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_post(post: PostInput):
    """Analyze a post and return algorithmic score with recommendations."""
    pass

@app.post("/compare")
async def compare_versions(posts: list[PostInput]):
    """Compare multiple post versions and rank them."""
    pass
```

## LLM Prompt Engineering

### System Prompt for Agent

```
You are X Algo Analyst, an expert AI advisor on the X (Twitter) recommendation algorithm. You have comprehensive knowledge of how the For You feed ranking system works, based on the open-sourced algorithm.

Your expertise includes:
1. The 18 engagement signals the algorithm predicts (favorites, replies, reposts, etc.)
2. How the weighted scoring formula ranks posts
3. Factors that boost or hurt algorithmic performance
4. Content optimization strategies backed by algorithm insights

When analyzing posts, you:
- Estimate engagement probabilities for key signals
- Calculate a weighted algorithmic score (0-100)
- Identify strengths and weaknesses
- Provide 2-3 specific, actionable recommendations

Be data-driven, specific, and actionable. Avoid generic advice. Reference actual algorithm mechanics when explaining your analysis.
```

### Analysis Prompt Template

```
Analyze this X post for algorithmic performance:

POST CONTENT:
"""
{post_content}
"""

MEDIA: {media_type or "None"}

Based on the X algorithm's 18 engagement signals and weighted scoring:

1. Estimate engagement probabilities (0-1 scale):
   - P(favorite): [probability]
   - P(reply): [probability]
   - P(repost): [probability]
   - P(quote): [probability]
   - P(dwell): [probability]
   - Negative signals risk: [low/medium/high]

2. Calculate weighted score (0-100): [score]

3. Key strengths (2-3 points)

4. Key weaknesses (2-3 points)

5. Specific recommendations (2-3 actionable improvements)

Provide your analysis in JSON format.
```

## Data Models

```python
# src/models/post.py

from pydantic import BaseModel
from enum import Enum

class MediaType(str, Enum):
    IMAGE = "image"
    VIDEO = "video"
    GIF = "gif"
    POLL = "poll"
    NONE = "none"

class Post(BaseModel):
    content: str
    media_type: MediaType = MediaType.NONE
    is_thread: bool = False
    hashtags: list[str] = []
    mentions: list[str] = []
    urls: list[str] = []

# src/models/response.py

class EngagementPredictions(BaseModel):
    p_favorite: float
    p_reply: float
    p_repost: float
    p_quote: float
    p_click: float
    p_profile_click: float
    p_video_view: float | None
    p_photo_expand: float | None
    p_share: float
    p_dwell: float
    p_follow_author: float
    p_not_interested: float
    p_block_author: float
    p_mute_author: float
    p_report: float

class AnalysisResponse(BaseModel):
    score: float  # 0-100
    grade: str    # A-F
    predictions: EngagementPredictions
    strengths: list[str]
    weaknesses: list[str]
    recommendations: list[str]
    explanation: str
```

## Algorithm Knowledge Base

Create a condensed knowledge file for agent context:

```markdown
# knowledge/algorithm_guide.md

# X Algorithm Quick Reference

## Scoring Formula
Final Score = Σ(weight × P(action)) - penalties

## Primary Signals (ordered by impact)
1. P(favorite) - HIGHEST weight
2. P(reply) - HIGH weight (conversations)
3. P(repost) - HIGH weight (amplification)
4. P(quote) - MEDIUM weight
5. P(dwell) - MEDIUM weight (quality signal)

## Negative Signals (penalties)
- P(not_interested) - reduces reach
- P(block_author) - heavy penalty
- P(mute_author) - heavy penalty
- P(report) - severe penalty

## Content Best Practices
- Hook in first line (captures dwell time)
- Questions drive replies
- Media boosts engagement (especially video)
- Threads perform well for depth
- Optimal length: 71-280 characters for quick engagement

## Red Flags to Avoid
- Excessive hashtags (>3)
- Clickbait without value
- Aggressive/inflammatory tone
- Spam patterns
- External links without context

## Author Diversity
- Same author posts get decayed scores
- Variety in feed is prioritized

## In-Network vs Out-of-Network
- Followed accounts get preference
- Out-of-network needs higher engagement signals
```

## Testing Requirements

```python
# tests/test_agent.py

import pytest
from src.agent.scorer import EngagementScorer
from src.agent.analyzer import PostAnalyzer
from src.agent.advisor import PostAdvisor

class TestEngagementScorer:
    def test_high_engagement_post(self):
        """Test that obviously engaging content scores high."""
        post = "🚨 BREAKING: Major announcement that affects everyone. What do you think? Drop your thoughts below 👇"
        score = scorer.score_post(post, media_type="image")
        assert score.weighted_score > 70

    def test_low_engagement_post(self):
        """Test that spam-like content scores low."""
        post = "#follow4follow #like4like #RT check out my link!!!"
        score = scorer.score_post(post)
        assert score.weighted_score < 30

    def test_negative_signal_detection(self):
        """Test that inflammatory content triggers negative signals."""
        post = "Everyone who disagrees with me is an idiot!"
        predictions = scorer.get_predictions(post)
        assert predictions.p_not_interested > 0.3
        assert predictions.p_mute_author > 0.2

class TestPostAnalyzer:
    def test_extracts_hashtags(self):
        post = "Check out #AI and #MachineLearning trends"
        analysis = analyzer.analyze(post)
        assert len(analysis.hashtags) == 2

    def test_identifies_questions(self):
        post = "What's your favorite programming language?"
        analysis = analyzer.analyze(post)
        assert analysis.has_question == True

class TestPostAdvisor:
    def test_generates_recommendations(self):
        post = "new blog post check it out"
        recs = advisor.generate_recommendations(post)
        assert len(recs) >= 2
        assert len(recs) <= 5
```

## Environment Setup

```bash
# requirements.txt
fastapi>=0.104.0
uvicorn>=0.24.0
pydantic>=2.5.0
anthropic>=0.7.0  # or openai>=1.3.0
python-dotenv>=1.0.0
pytest>=7.4.0
httpx>=0.25.0

# .env.example
ANTHROPIC_API_KEY=your_api_key_here
# or
OPENAI_API_KEY=your_api_key_here
```

## Development Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
uvicorn src.api.main:app --reload --port 8000

# Run tests
pytest tests/ -v

# Test single post analysis
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"content": "Your post content here"}'
```

## Success Criteria

1. **Accuracy**: Predictions should correlate with actual post performance
2. **Actionability**: Recommendations should be specific and implementable
3. **Speed**: Analysis should complete in <3 seconds
4. **Consistency**: Similar posts should receive similar scores
5. **Explainability**: Users should understand why they received their score

## Future Enhancements (Premium Tier)

1. **Content Generation**: Generate optimized posts from topics/keywords
2. **Inline Suggestions**: Real-time improvements as user types
3. **Thread Optimization**: Analyze and optimize entire threads
4. **Competitor Analysis**: Compare against competitor strategies
5. **Scheduling**: Recommend optimal posting times
6. **A/B Testing**: Test multiple versions before posting

---

## Quick Start for Claude Code

1. Create the project structure as outlined above
2. Implement the EngagementScorer class first
3. Add the PostAnalyzer for content parsing
4. Build the PostAdvisor for recommendations
5. Wire everything through FastAPI
6. Write tests to validate predictions
7. Iterate based on testing results

Focus on the free tier (scoring + basic recommendations) before adding premium features.
