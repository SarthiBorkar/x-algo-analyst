# X Algo Analyst

An AI-powered API that analyzes X (Twitter) posts and predicts their algorithmic performance based on the open-sourced X recommendation algorithm.

## Overview

X Algo Analyst helps content creators optimize their posts by:

- Predicting engagement probabilities for 18 algorithm signals
- Calculating algorithmic performance scores (0-100)
- Identifying content strengths and weaknesses
- Providing actionable optimization recommendations

## Features

- **Multi-Provider LLM Support**: Automatic fallback between Anthropic, OpenAI, Groq, and Perplexity
- **Engagement Prediction**: Estimates probabilities for favorites, replies, reposts, and other signals
- **Content Analysis**: Detects spam patterns, tone, and structural issues
- **Smart Recommendations**: Generates specific, actionable improvements
- **Rate Limiting**: Built-in protection against API abuse
- **REST API**: FastAPI-based endpoints with interactive documentation

## Installation

### Prerequisites

- Python 3.11 or higher
- At least one LLM provider API key (Groq, Anthropic, OpenAI, or Perplexity)

### Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment variables:
```bash
cp .env.example .env
```

Edit `.env` and add your API key(s):
```bash
GROQ_API_KEY=your_key_here
# Or use any other provider
ANTHROPIC_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here
PERPLEXITY_API_KEY=your_key_here
```

3. Start the API server:
```bash
python3 run.py
```

The API will be available at `http://localhost:8000`

## API Usage

### Analyze a Post

**Endpoint**: `POST /analyze`

**Request**:
```json
{
  "content": "Your post content here",
  "media_type": "image",
  "is_thread": false
}
```

**Response**:
```json
{
  "score": 75.2,
  "grade": "B",
  "predictions": {
    "p_favorite": 0.65,
    "p_reply": 0.52,
    "p_repost": 0.38,
    "...": "..."
  },
  "strengths": ["..."],
  "weaknesses": ["..."],
  "recommendations": [
    {
      "type": "engagement",
      "title": "Add specific call-to-action",
      "description": "...",
      "impact": "high"
    }
  ],
  "explanation": "..."
}
```

### Compare Posts

**Endpoint**: `POST /compare`

Compare multiple post variations to determine which performs best.

**Request**:
```json
{
  "posts": [
    {"content": "Version 1", "media_type": "none"},
    {"content": "Version 2", "media_type": "image"}
  ]
}
```

## Documentation

- **Interactive API Docs**: http://localhost:8000/docs
- **Algorithm Reference**: See `knowledge/algorithm_guide.md`
- **Setup Guide**: See `SETUP_GUIDE.md`

## Configuration

### LLM Provider Priority

Configure provider order in `.env`:
```bash
LLM_PROVIDER_ORDER=groq,anthropic,openai,perplexity
```

The system automatically rotates to the next provider on failure.

### Rate Limits

Default limits (configurable in `.env`):
- 10 requests per minute per IP
- 50 requests per hour per IP

## Project Structure

```
x-algo-analyst/
├── src/
│   ├── agent/          # Core analysis engine
│   ├── models/         # Data models
│   ├── api/            # FastAPI application
│   └── utils/          # LLM client and utilities
├── tests/              # Test suite
├── knowledge/          # Algorithm documentation
└── requirements.txt    # Dependencies
```

## Testing

Run the test suite:
```bash
pytest tests/ -v
```

## License

This project is for educational and research purposes.

## Acknowledgments

Based on the open-sourced X recommendation algorithm.
