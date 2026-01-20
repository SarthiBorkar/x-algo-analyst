# X Algo Analyst 🚀

An AI-powered agent that analyzes X (Twitter) posts and predicts their algorithmic performance based on the open-sourced X recommendation algorithm.

## 🎯 What It Does

X Algo Analyst helps content creators optimize their posts for better reach by:

1. **Predicting Engagement**: Estimates probabilities for all 18 X algorithm signals (favorites, replies, reposts, etc.)
2. **Scoring Performance**: Calculates a weighted algorithmic score (0-100) with letter grade
3. **Identifying Issues**: Flags spam patterns, controversial tone, and other ranking penalties
4. **Providing Recommendations**: Generates 2-5 specific, actionable improvements

## 🏗️ Architecture

The agent uses a multi-provider LLM approach with automatic fallback:

- **Primary**: Groq (fast, free tier)
- **Fallback**: Anthropic Claude, OpenAI, Perplexity
- **Rate Limiting**: 10 requests/minute, 50 requests/hour (free tier)
- **Algorithm Context**: Based on the open-sourced X recommendation algorithm

### Components

```
src/
├── agent/              # Core AI agent logic
│   ├── scorer.py       # Predicts 18 engagement signals
│   ├── analyzer.py     # Analyzes post structure
│   └── advisor.py      # Generates recommendations
├── models/             # Pydantic data models
│   ├── post.py         # Post input models
│   └── response.py     # Analysis response models
├── api/                # FastAPI application
│   └── main.py         # API endpoints with rate limiting
└── utils/              # Utilities
    ├── llm_client.py   # Multi-provider LLM client
    └── rate_limiter.py # Rate limiting middleware
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- At least one LLM API key (Groq, Anthropic, OpenAI, or Perplexity)

### Installation

1. **Clone the repository**
```bash
cd x-algo-analyst
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```bash
# At least one is required
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
PERPLEXITY_API_KEY=your_key_here

# Provider priority (comma-separated)
LLM_PROVIDER_ORDER=groq,anthropic,openai,perplexity

# Rate limits (free tier)
RATE_LIMIT_PER_MINUTE=10
RATE_LIMIT_PER_HOUR=50
```

### Running the API

```bash
# Development mode with auto-reload
python -m uvicorn src.api.main:app --reload --port 8000

# Production mode
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## 📚 API Usage

### Analyze a Single Post

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Just launched a new AI tool that analyzes code quality! What do you think? 🚀",
    "media_type": "image",
    "is_thread": false
  }'
```

**Response:**
```json
{
  "score": 78.5,
  "grade": "B",
  "predictions": {
    "p_favorite": 0.65,
    "p_reply": 0.52,
    "p_repost": 0.38,
    "p_dwell": 0.58,
    "p_not_interested": 0.08,
    "...": "..."
  },
  "strengths": [
    "Strong visual element (image) boosts engagement",
    "Question format drives replies effectively",
    "Clear value proposition in first line"
  ],
  "weaknesses": [
    "Could benefit from more specific call-to-action",
    "Emoji usage might reduce perceived professionalism"
  ],
  "recommendations": [
    {
      "type": "engagement",
      "title": "Add specific CTA",
      "description": "Replace 'What do you think?' with 'Drop your experience in the comments'",
      "impact": "medium"
    }
  ],
  "explanation": "This post scores well (B grade) due to strong visual content...",
  "provider_used": "groq"
}
```

### Compare Multiple Versions

```bash
curl -X POST http://localhost:8000/compare \
  -H "Content-Type: application/json" \
  -d '{
    "posts": [
      {
        "content": "New AI tool launched! What do you think?",
        "media_type": "none"
      },
      {
        "content": "🚀 Just shipped our AI code analyzer! It detects bugs 10x faster. What's your biggest code review pain point?",
        "media_type": "image"
      }
    ]
  }'
```

**Response:**
```json
{
  "analyses": [
    { "score": 45.2, "grade": "F", "..." },
    { "score": 82.7, "grade": "B+", "..." }
  ],
  "ranking": [1, 0],
  "recommendation": "Version 2 is recommended with a score of 82.7/100..."
}
```

### Check Rate Limit Status

```bash
curl http://localhost:8000/stats
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_agent.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## 📊 The 18 Engagement Signals

The X algorithm predicts these engagement signals (used for scoring):

### Positive Signals (Boost Ranking)
- `P(favorite)` - Like probability (PRIMARY signal, highest weight)
- `P(reply)` - Reply probability (drives conversation)
- `P(repost)` - Repost probability (amplification)
- `P(quote)` - Quote tweet probability
- `P(dwell)` - Extended viewing time
- `P(click)` - Click-through probability
- `P(video_view)` - Video quality view (if video present)
- `P(photo_expand)` - Photo expansion (if image present)
- Plus 6 more...

### Negative Signals (Hurt Ranking)
- `P(not_interested)` - Mark as not interested
- `P(block_author)` - Block the author (heavy penalty)
- `P(mute_author)` - Mute the author (heavy penalty)
- `P(report)` - Report the post (severe penalty)

## 🎓 Algorithm Insights

Based on the open-sourced X algorithm:

1. **P(favorite) is the PRIMARY ranking signal** - Optimize for likes above all else
2. **Replies and reposts drive amplification** - Questions and shareable insights perform well
3. **Negative signals have heavy penalties** - Avoid spam patterns and controversial tone
4. **Author diversity matters** - Repeated posts from same author get decayed scores
5. **In-network posts rank higher** - Posts from followed accounts get preference

## 🔒 Rate Limiting

Free tier limits (configurable in `.env`):
- **10 requests/minute** per IP
- **50 requests/hour** per IP

Rate limit headers are included in all responses:
```
X-RateLimit-Limit-Minute: 10
X-RateLimit-Remaining-Minute: 7
X-RateLimit-Reset-Minute: 1234567890
```

## 🛠️ Configuration

### LLM Provider Priority

Configure provider order in `.env`:
```bash
LLM_PROVIDER_ORDER=groq,anthropic,openai,perplexity
```

The system automatically rotates to the next provider if one fails.

### Recommended Free Tier Models

- **Groq**: `llama-3.1-8b-instant` (default, very fast)
- **Anthropic**: `claude-3-haiku-20240307` (good quality)
- **OpenAI**: `gpt-3.5-turbo` (reliable)
- **Perplexity**: `llama-3.1-sonar-small-128k-online` (with web search)

## 📖 API Documentation

Interactive API docs available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔧 Project Structure

```
x-algo-analyst/
├── src/
│   ├── agent/              # Core AI agent
│   ├── models/             # Data models
│   ├── api/                # FastAPI app
│   └── utils/              # Utilities
├── knowledge/              # Algorithm knowledge base
│   └── algorithm_guide.md  # X algorithm reference
├── x-algorithm/            # Open-source X algorithm (reference)
├── tests/                  # Test suite
├── requirements.txt        # Python dependencies
├── .env.example            # Environment template
└── README.md              # This file
```

## 🚧 Roadmap

### Current: Free Tier MVP ✅
- Single post analysis
- 18 engagement signal predictions
- Weighted scoring (0-100)
- Actionable recommendations
- Multi-provider LLM with fallback
- Rate limiting

### Future: Premium Features
- [ ] Real-time post generation from topics
- [ ] Inline editing suggestions
- [ ] Thread optimization
- [ ] Competitor analysis
- [ ] Optimal posting time recommendations
- [ ] A/B testing with analytics
- [ ] Chrome extension for in-app analysis

## 🤝 Contributing

This is an MVP built for analyzing X posts using the open-sourced algorithm. Contributions are welcome!

## 📄 License

This project is for educational and research purposes, based on the publicly available X recommendation algorithm.

## 🙏 Acknowledgments

- X (Twitter) for open-sourcing their recommendation algorithm
- The algorithm knowledge base is derived from the official X algorithm repository
- Built with FastAPI, Anthropic Claude, and other amazing open-source tools

## 📞 Support

For issues, questions, or feature requests, please open an issue on GitHub.

---

**Built by analyzing how X's algorithm actually works** 🎯
